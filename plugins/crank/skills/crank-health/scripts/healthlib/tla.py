"""The model check row: offers a first TLA+ model where the code interleaves.

The offer reads a project's non-test source files and executes nothing. It stays silent when a
runnable model (`X.tla` with `X.cfg` beside it) is committed.
"""

from __future__ import annotations

import posixpath
import re
from functools import partial

from . import grade, runner
from . import inventory as inv
from .runner import Row, Run

TOOL = "model check"
# This skip rule is the model check's own, not `inv.is_test_path`: it drops the test directories
# and keeps `spec/` and `specs/`, where a model lives (spec decision 7).
SKIP_DIRS = {"test", "tests", "__tests__", "e2e", "testing"}
CAP = 5
STRONG = {"lock", "lease", "cas", "channel", "rowlock"}
COMMENT_PREFIXES = ("#", "//", "*", "/*")

# (kind, pattern) per language, from `.crank/health-model-check/signals.md`, applied per line.
SIGNALS: dict[str, list[tuple[str, re.Pattern[str]]]] = {
    "js-ts": [
        ("lock", re.compile(r"\bnavigator\.locks\b|\bnew\s+(Async)?Mutex\s*\(|\bnew\s+Semaphore\s*\(|\basync-mutex\b|\bproper-lockfile\b|\blockfile\.lock\b|\bflock\b")),
        ("spawn", re.compile(r"\bnew\s+Worker\s*\(|\bworker_threads\b|\bcluster\.fork\b|\bSharedArrayBuffer\b|\bAtomics\.")),
        ("cas", re.compile(r"\bcompareAndSwap\b|\bAtomics\.compareExchange\b")),
        ("race", re.compile(r"\bPromise\.(race|any)\s*\(")),
        ("queue", re.compile(r"\bp-(queue|limit|retry)\b|\bbullmq\b|\bnew\s+(PQueue|Queue)\s*\(|\bamqplib\b|\bkafkajs\b")),
        ("retry", re.compile(r"\b(maxRetries|retryCount|retryDelay|retryAttempts|maxAttempts|exponentialBackoff|backoffMs)\b")),
        ("tx", re.compile(r"\.\$?transaction\s*\(|\bbeginTransaction\b|\bBEGIN\s+TRANSACTION\b", re.I)),
        ("state", re.compile(r"\bxstate\b|\bcreateMachine\s*\(|\bnew\s+StateMachine\b")),
    ],
    "python": [
        ("lock", re.compile(r"\b(threading|asyncio|multiprocessing)\.(R?Lock|Condition|Barrier)\s*\(|\bfcntl\.(flock|lockf)\b|\bfilelock\b|\bFileLock\b|\bportalocker\b|\bmsvcrt\.locking\b")),
        ("signal", re.compile(r"\b(threading|asyncio|multiprocessing)\.Event\s*\(")),
        ("throttle", re.compile(r"\b(threading|asyncio|multiprocessing)\.(Bounded)?Semaphore\s*\(")),
        ("spawn", re.compile(r"\bthreading\.Thread\s*\(|\b(ThreadPool|ProcessPool)Executor\s*\(|\bmultiprocessing\.(Process|Pool)\b|\brun_in_executor\b|\bThreadingHTTPServer\s*\(|\bThreadingMixIn\b|\basyncio\.(create_task|TaskGroup|ensure_future)\s*\(")),
        ("race", re.compile(r"\bFIRST_COMPLETED\b|\basyncio\.wait\s*\(")),
        ("queue", re.compile(r"\b(queue|asyncio|multiprocessing)\.(Priority|LIFO)?Queue\s*\(|\bcelery\b|@shared_task|\bdramatiq\b|\bkombu\b")),
        ("retry", re.compile(r"\btenacity\b|\bbackoff\.on_exception\b|\bmax_retries\b|\bretry_count\b|\bretry_delay\b")),
        ("tx", re.compile(r"\bsession\.begin\b|\btransaction\.atomic\b|\bBEGIN\s+TRANSACTION\b")),
        ("state", re.compile(r"\bfrom\s+transitions\s+import\b|\bStateMachine\b")),
    ],
    "go": [
        ("lock", re.compile(r"\bsync\.(RW)?Mutex\b|\bsync\.Cond\b|\.(R)?Lock\(\)|\bsyscall\.Flock\b|\bsemaphore\.NewWeighted\b|\bgofrs/flock\b")),
        ("channel", re.compile(r"\bmake\(\s*chan\b|<-chan\b|\bchan<-|\bchan\s+(struct|error|bool|int)\b|\bselect\s*\{")),
        ("spawn", re.compile(r"\bgo\s+func\s*\(|^\s*go\s+[\w.]+\(|\berrgroup\b|\bsync\.WaitGroup\b")),
        ("cas", re.compile(r"\bCompareAndSwap\w*\b|\bResourceVersion\b")),
        ("atomic", re.compile(r"\batomic\.(Add|Load|Store|Swap)\w*\b|\batomic\.(Int32|Int64|Uint32|Uint64|Bool|Pointer|Value)\b")),
        ("race", re.compile(r"\btime\.(NewTicker|NewTimer|AfterFunc)\s*\(")),
        ("retry", re.compile(r"\bbackoff\.|\bretry\.(Do|Retry)\b|\bmaxRetries\b|\bMaxRetries\b|\bretryCount\b")),
        ("tx", re.compile(r"\.Begin(Tx)?\(|\.Txn\(|\bWithTx\b")),
        ("queue", re.compile(r"\bamqp\b|\bsarama\b|\basynq\b|\bworkerpool\b")),
    ],
    "c-cpp": [
        ("lock", re.compile(r"\bstd::(recursive_|timed_|shared_)?(mutex|lock_guard|unique_lock|scoped_lock|shared_lock|condition_variable\w*|counting_semaphore|binary_semaphore)\b|\bpthread_(mutex|rwlock|cond|spin)\w*|\bsem_(wait|post|init)\b|\b(Enter|Leave)CriticalSection\b|\bCRITICAL_SECTION\b|\btbb::\w*mutex\b|\bboost::(recursive_)?mutex\b|\bQMutex(Locker)?\b|\bQReadWriteLock\b|\bwxMutex\b|\bomp_(set|init)_lock\b|\bflock\s*\(|\bF_SETLKW?\b")),
        ("spawn", re.compile(r"\bstd::(thread|jthread|async|packaged_task)\b|\bpthread_create\b|\bCreateThread\b|\b_beginthread(ex)?\b|\btbb::task_group\b|\bQThread\b|\bQtConcurrent\b|\bboost::thread\b|\bfork\s*\(\s*\)|\bwxThread\b")),
        ("cas", re.compile(r"\bcompare_exchange_(weak|strong)\b|\b__sync_(val|bool)_compare_and_swap\b|\bInterlockedCompareExchange\w*")),
        ("atomic", re.compile(r"\bstd::atomic\w*|\b__atomic_\w+|\bmemory_order_\w+|\bQAtomic\w+")),
        ("queue", re.compile(r"\bThreadPool\b|\bthread_pool\b|\bmoodycamel\b")),
    ],
    # unvalidated: no real hit in the survey behind these, checked on synthetic lines only
    "csharp": [
        ("lock", re.compile(r"(^|[;{}\s])lock\s*\(\s*[\w.]+\s*\)|\b(SemaphoreSlim|ReaderWriterLockSlim|CountdownEvent)\b|\bMonitor\.(Enter|TryEnter|Wait|Pulse)\b|\bnew\s+Mutex\s*\(|\bAsyncLock\b|\bNito\.AsyncEx\b")),
        ("signal", re.compile(r"\b(ManualResetEventSlim|ManualResetEvent|AutoResetEvent)\b")),
        ("spawn", re.compile(r"\bTask\.(Run|Factory\.StartNew)\s*\(|\bnew\s+Thread\s*\(|\bThreadPool\.QueueUserWorkItem\b|\bBackgroundService\b|\bIHostedService\b")),
        ("race", re.compile(r"\bTask\.WhenAny\b|\bPeriodicTimer\b|\bnew\s+(System\.Timers\.)?Timer\s*\(")),
        ("channel", re.compile(r"\bChannel\.Create(Bounded|Unbounded)\b|\bSystem\.Threading\.Channels\b|\bBlockingCollection\b|\bActionBlock\b|\bBufferBlock\b")),
        ("queue", re.compile(r"\bConcurrent(Queue|Bag|Stack)\b|\bConcurrentDictionary\b")),
        ("cas", re.compile(r"\bInterlocked\.CompareExchange\b|\bDbUpdateConcurrencyException\b|\[ConcurrencyCheck\]|\bRowVersion\b|\bIsConcurrencyToken\b|\bIsRowVersion\b")),
        ("atomic", re.compile(r"\bInterlocked\.\w+|\bVolatile\.(Read|Write)\b")),
        ("retry", re.compile(r"\bPolly\b|\bWaitAndRetry\w*\b|\bRetryPolicy\b|\bRetryAsync\b|\bmaxRetries\b|\bretryCount\b")),
        ("tx", re.compile(r"\bBeginTransaction(Async)?\b|\bTransactionScope\b")),
    ],}
ALL_LANGUAGES: list[tuple[str, re.Pattern[str]]] = [
        ("rowlock", re.compile(r"\bFOR UPDATE\b|\bSKIP LOCKED\b|\bBEGIN IMMEDIATE\b|\bUPDLOCK\b|\bISOLATION LEVEL SERIALIZABLE\b|\bwith_for_update\b|\bselect_for_update\b")),
        ("cas", re.compile(r"\bAND\s+(row_?)?version\s*=\s*(\?|\$\d|:\w+|@\w+|%s)|\bversion\s*=\s*(\w+\.)?version\s*\+\s*1\b|\bIf-Match\b|\boptimistic\s*(lock|concurrenc)", re.I)),
        ("lease", re.compile(r"\bredlock\b|\bsetnx\b|\bSET\b.*\bNX\b.*\b(EX|PX)\b|\bleaderelection\b|\b(acquire|renew|release)_?lease\w*|\blease_?(id|ttl|expir\w*)\b", re.I)),
        ("lock", re.compile(r"\bEEXIST\b")),
        ("idem", re.compile(r"\bidempoten(cy|t)[-_ ]?(key|token)\b|Idempotency-Key")),
        ("heartbeat", re.compile(r"\bheartbeat", re.I)),
]


def runnable_models(inventory: inv.Inventory) -> list[str]:
    """Sorted repo-relative `.tla` paths with a same-stem `.cfg` beside them, in the selection,
    outside test and snapshot directories."""
    files = set(inventory.files)
    models = []
    for rel in sorted(files):
        stem, ext = posixpath.splitext(rel)
        if ext != ".tla" or stem + ".cfg" not in files or not inventory.in_selection(rel):
            continue
        if any(p in SKIP_DIRS or p in inv.SNAPSHOT_NAMES for p in rel.split("/")[:-1]):
            continue
        models.append(rel)
    return models


def home(inventory: inv.Inventory, rel: str) -> str:
    """The scanned project whose directory is the longest prefix of `rel`, else `repo`."""
    dirs = [p.dir for p in inventory.scanned()]
    owner = grade.owner_of(rel, dirs)
    return owner if owner in dirs else "repo"


def offer(run: Run, project: inv.Project) -> Row:
    row = Row(project=project.dir, language="repo-wide", categories="test quality", tool=TOOL)
    row.provenance = "reads the source files, runs nothing"
    row.job = partial(_offer, run, project)
    return row


def plan_models(run: Run) -> list[Row]:
    return []


def _offer(run: Run, project: inv.Project, row: Row) -> None:
    if any(home(run.inv, m) in (project.dir, "repo") for m in runnable_models(run.inv)):
        row.unmeasured = "a runnable model is committed"
        return
    per_file = {}
    for language, files in project.files.items():
        for rel in files:
            if inv.is_test_path(rel) or inv.under_snapshot(rel):
                continue
            hits = _hits(runner.read_text(run.repo / rel), SIGNALS[language] + ALL_LANGUAGES)
            if hits:
                per_file[rel] = hits
    total: dict[str, int] = {}
    for hits in per_file.values():
        for kind, n in hits.items():
            total[kind] = total.get(kind, 0) + n
    ranked = sorted(total.items(), key=lambda kv: (-kv[1], kv[0]))
    counts = ", ".join(f"{kind} {n}" for kind, n in ranked)
    row.unmeasured = f"{counts} in non-test source" if counts else "no interleaving signal in non-test source"
    top = sorted(per_file.items(), key=lambda kv: (-len(kv[1]), -sum(kv[1].values()), kv[0]))[:3]
    row.notes = [f"top file: {rel} ({', '.join(sorted(hits))})" for rel, hits in top]
    if sum(n for kind, n in total.items() if kind in STRONG) >= 2 and len(total) >= 2:
        scope = set(run.inv.files)
        anchor = next((m for m in project.manifests if m in scope), "")
        message = f"{counts}; no runnable model; a first TLA+ model is the check to offer"
        row.add(anchor, "", "test quality", "none", "info", message, graded=False, reason="an offer, never graded")


def _hits(text: str, patterns: list[tuple[str, re.Pattern[str]]]) -> dict[str, int]:
    hits: dict[str, int] = {}
    for line in text.splitlines():
        if line.lstrip().startswith(COMMENT_PREFIXES):
            continue
        for kind in {kind for kind, pattern in patterns if pattern.search(line)}:
            hits[kind] = hits.get(kind, 0) + 1
    return hits
