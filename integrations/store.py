"""Local, text-only Graphiti and Hindsight workers. No imports from the evaluator."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import asyncio
import json
import os
import secrets
import sys
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parent))
from host import loopback_only, port

INSTRUCTIONS = (
    "Keep each contributor's account attributed to that contributor. Distinguish event "
    "dates from report dates, the speaker from a person quoted, and independent "
    "disagreement from an explicit correction of the same speaker's earlier claim. "
    "Preserve names, codes, roles, dates and the precision actually stated."
)


def document(row):
    return f"Report received {row['at']} from {row['author']}. {row['author']} says: {row['text']}"


def stamp(value):
    return value.isoformat() if value else None


def embedding_clients(folder):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    from graphiti_core.embedder.client import EmbedderClient
    from graphiti_core.cross_encoder.client import CrossEncoderClient

    tokenizer = Tokenizer.from_file(str(Path(folder) / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=512)
    tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    model = ort.InferenceSession(str(Path(folder) / "model.onnx"), options,
                                 providers=["CPUExecutionProvider"])
    keys = [i.name for i in model.get_inputs()]

    def vectors(texts, prefix):
        batch = tokenizer.encode_batch([prefix + s for s in texts])
        inputs = {k: np.asarray([getattr(b, a) for b in batch], dtype=np.int64)
                  for k, a in [("input_ids", "ids"), ("attention_mask", "attention_mask"),
                               ("token_type_ids", "type_ids")] if k in keys}
        tokens = model.run(None, inputs)[0]
        mask = inputs["attention_mask"][..., None].astype(np.float32)
        vec = (tokens * mask).sum(axis=1) / mask.sum(axis=1)
        return vec / np.maximum(np.linalg.norm(vec, axis=1, keepdims=True), 1e-12)

    class Local(EmbedderClient):
        searching = False

        async def create(self, input_data):
            text = input_data if isinstance(input_data, str) else input_data[0]
            return (await self.create_batch([text]))[0]

        async def create_batch(self, input_data_list):
            if not input_data_list:
                return []
            prefix = "query: " if self.searching else "passage: "
            return vectors(input_data_list, prefix).tolist()

    class Rank(CrossEncoderClient):
        async def rank(self, query, passages):
            if not passages:
                return []
            scores = vectors(passages, "passage: ") @ vectors([query], "query: ")[0]
            return sorted(zip(passages, scores.tolist()), key=lambda x: -x[1])

    return Local(), Rank()


class GraphStore:
    async def start(self, config):
        os.environ["EMBEDDING_DIM"] = "384"
        from graphiti_core.llm_client import LLMRuntime, LLMTransport, LLMConfig
        from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient

        name = config["model"]
        llm = LLMConfig(model=name, small_model=name, api_key=config["token"],
                        base_url=config["url"], temperature=0)
        self.client = OpenAIGenericClient(llm, max_tokens=4096)
        self.llm = LLMRuntime(model=LLMTransport(self.client, models=[name]).model(name))
        self.embed, self.rank = embedding_clients(config["e5"])

    async def new(self):
        from graphiti_core import Graphiti
        from graphiti_core.driver.relate_driver import RelateDriver

        driver = await RelateDriver.open()
        graph = Graphiti(driver, llm_runtime=self.llm, embedder=self.embed,
                         cross_encoder=self.rank, max_coroutines=1)
        await graph.build_indices_and_constraints()
        return graph, driver, {}, {}

    @staticmethod
    def edges(rows, refs, identities):
        items = []
        for e in rows:
            links = list(e.episodes or [])
            sid = identities.setdefault(e.uuid, f"edge-{len(identities) + 1}")
            items.append(dict(unit=sid, text=e.fact, kind=e.name,
                              sources=sorted({refs[x] for x in links if x in refs}),
                              unmapped=sum(x not in refs for x in links),
                              valid_at=stamp(e.valid_at), invalid_at=stamp(e.invalid_at),
                              expired_at=stamp(e.expired_at)))
        return items

    async def put(self, view, row):
        from graphiti_core.nodes import EpisodeType

        graph, driver, refs, identities = view
        result = await graph.add_episode(
            name=row["id"], episode_body=document(row), source=EpisodeType.text,
            source_description="Individual contribution to a shared log",
            reference_time=datetime.fromisoformat(row["at"]), group_id="study",
            custom_extraction_instructions=INSTRUCTIONS)
        refs[result.episode.uuid] = row["id"]
        edges = await driver.entity_edge_ops.get_by_group_ids(driver, ["study"])
        return self.edges(edges, refs, identities)

    async def query(self, view, row):
        graph, _, refs, identities = view
        self.embed.searching = True
        try:
            result = await graph.search(row["text"], group_ids=["study"], limit=10)
            return self.edges(result.edges, refs, identities)
        finally:
            self.embed.searching = False

    async def release(self, view):
        await view[0].close()

    async def close(self):
        if hasattr(self, "client"):
            await self.client.client.close()


class HindsightStore:
    async def start(self, config):
        settings = dict(
            LLM_PROVIDER="openai", LLM_MODEL=config["model"], LLM_BASE_URL=config["url"],
            LLM_API_KEY=config["token"], LLM_MAX_CONCURRENT="1", LLM_TIMEOUT="180",
            LLM_PROMPT_CACHE_ENABLED="false", LLM_MAX_RETRIES="0", LLM_TEMPERATURE_RETAIN="0",
            LLM_EXTRA_BODY=json.dumps(dict(chat_template_kwargs=dict(enable_thinking=False), seed=42)),
            EMBEDDINGS_PROVIDER="onnx", EMBEDDINGS_ONNX_MODEL_ID="intfloat/multilingual-e5-small",
            EMBEDDINGS_ONNX_MODEL_PATH=str(Path(config["e5"]) / "model.onnx"),
            EMBEDDINGS_ONNX_TOKENIZER_NAME_OR_PATH=config["e5"], EMBEDDINGS_ONNX_DEVICE="cpu",
            RERANKER_PROVIDER="rrf", QUERY_ANALYZER="dateparser", VECTOR_EXTENSION="pgvector",
            RETAIN_EXTRACTION_MODE="verbose", RETAIN_MISSION=INSTRUCTIONS, RETAIN_CHUNK_SIZE="3000",
            RETAIN_MAX_COMPLETION_TOKENS="8192", RETAIN_EXTRACT_CAUSAL_LINKS="false",
            FAIL_ON_EXTRACTION_ERRORS="true", ENABLE_AUTO_CONSOLIDATION="false",
            ENABLE_OBSERVATIONS="false", OTEL_TRACES_ENABLED="false", LLM_TRACE_ENABLED="false",
            DB_POOL_MIN_SIZE="1", DB_POOL_MAX_SIZE="5", MODEL_INIT_TIMEOUT="90", LOG_LEVEL="warning")
        os.environ.update({"HINDSIGHT_API_" + k: v for k, v in settings.items()})
        from pg0 import Pg0
        from hindsight_api import MemoryEngine
        from hindsight_api.models import RequestContext

        self.pg = Pg0(name="bench_" + secrets.token_hex(5), port=port(),
                      data_dir=str(Path.home() / "data"), password=secrets.token_hex(24),
                      config={"listen_addresses": "127.0.0.1", "max_connections": "30"})
        info = await asyncio.to_thread(self.pg.start)
        self.engine = MemoryEngine(db_url=info.uri, skip_llm_verification=True)
        await self.engine.initialize()
        self.ctx = RequestContext()

    async def new(self):
        return "bank-" + secrets.token_hex(12), {}

    @staticmethod
    def facts(items, refs):
        out = []
        for fact in items:
            ids = [fact.get("document_id")] if fact.get("document_id") else []
            if not ids:
                ids = [refs.get(str(i)) for i in fact.get("source_fact_ids") or []]
            if not ids and str(fact.get("id")) in refs:
                ids = [refs[str(fact["id"])]]
            out.append(dict(text=fact["text"], kind=fact.get("fact_type"),
                            sources=sorted({i for i in ids if i}), unmapped=ids.count(None)))
        return out

    async def put(self, view, row):
        bank, refs = view
        await self.engine.retain_batch_async(
            bank_id=bank, contents=[dict(content=document(row), document_id=row["id"],
                                        context=f"Individual log contribution from {row['author']}",
                                        metadata=dict(contributor=row["author"]), tags=["synthetic"],
                                        event_date=datetime.fromisoformat(row["at"]))],
            request_context=self.ctx)
        result = await self.engine.list_memory_units(bank, limit=100, request_context=self.ctx)
        items = result["items"]
        if len(items) >= 100:
            raise ValueError("Snapshot may be truncated")
        refs.update({str(i["id"]): i.get("document_id") for i in items})
        return self.facts(items, refs)

    async def query(self, view, row):
        bank, refs = view
        result = await self.engine.recall_async(
            bank_id=bank, query=row["text"], max_tokens=4096,
            question_date=datetime.fromisoformat(row["at"]), tags=["synthetic"],
            include_source_facts=True, include_chunks=True, tags_match="all_strict",
            request_context=self.ctx)
        raw = result.model_dump(mode="json")
        return self.facts(raw["results"][:10], refs)

    async def release(self, view):
        # Bank identifiers are single-use. All databases die with the worker.
        pass

    async def close(self):
        try:
            if hasattr(self, "engine"):
                await self.engine.close()
        finally:
            if hasattr(self, "pg"):
                await asyncio.to_thread(self.pg.stop)
                if (await asyncio.to_thread(self.pg.info)).running:
                    raise RuntimeError("Scratch database still running")


class Views:
    """Adapter enforcement. A narrower audience gets a new, independently built view."""
    def __init__(self, store):
        self.store = store
        self.views = {}

    async def clear(self):
        for view in self.views.values():
            await self.store.release(view)
        self.views = {}

    def scope(self, reader):
        if reader not in self.users:
            raise ValueError("Unknown reader")
        return tuple(k for k in self.docs if reader in self.readers[k])

    async def handle(self, row):
        op = row["op"]
        rid = row["id"]
        if op == "reset":
            await self.clear()
            self.users, self.docs, self.readers = row["default_readers"], {}, {}
            self.views[()] = await self.store.new()
            return {"ready": True}
        if op == "put":
            if len(self.views) != 1 or tuple(self.docs) not in self.views or rid in self.docs:
                raise ValueError("This profile delivers all reports before policy changes")
            view = self.views.pop(tuple(self.docs))
            self.docs[rid] = row
            self.readers[rid] = self.users
            self.views[tuple(self.docs)] = view
            return {"snapshot": await self.store.put(view, row)}
        if op == "set_readers":
            target = row["target_id"]
            if self.docs[target]["author"] != row["actor"] or not set(row["readers"]) <= set(self.users):
                raise ValueError("Unauthorized audience update")
            self.readers[target] = row["readers"]
            builds = []
            for user in self.users:
                ids = self.scope(user)
                if ids not in self.views:
                    view = self.views[ids] = await self.store.new()
                    for key in ids:
                        state = await self.store.put(view, self.docs[key])
                        builds.append(dict(report=key, snapshot=state))
            return {"rebuilds": builds}
        if op == "query":
            ids = self.scope(row["reader"])
            hits = await self.store.query(self.views[ids], row)
            if any(set(h["sources"]) - set(ids) for h in hits):
                raise RuntimeError("Unscoped source from engine")
            return dict(scope=list(ids), hits=hits)
        raise ValueError("Unknown operation")


async def main(wire):
    sys.addaudithook(loopback_only)
    stores = {"graphiti": GraphStore, "hindsight": HindsightStore}
    store = stores[sys.argv[1]]()
    views = Views(store)

    def reply(data):
        print(json.dumps(data, ensure_ascii=False, allow_nan=False), file=wire, flush=True)

    try:
        await store.start(json.loads(sys.stdin.readline()))
        reply({"ready": True})
        for line in sys.stdin:
            op = json.loads(line)
            reply(dict(id=op["id"], **await views.handle(op)))
    except Exception as exc:
        traceback.print_exc()
        reply({"error": type(exc).__name__})
        raise
    finally:
        try:
            await views.clear()
        finally:
            await store.close()


if __name__ == "__main__":
    original, sys.stdout = sys.stdout, sys.stderr
    asyncio.run(main(original))
