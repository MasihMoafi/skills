"""Use only Kaggle's remote model proxy. One active writer per directory."""
import concurrent.futures as cf
import fcntl
import json
import re
import time
import threading
import requests
from kaggle import api
from study import LOG, pairs, read

out = LOG.open('a')
fcntl.flock(out, fcntl.LOCK_EX | fcntl.LOCK_NB)
done = read()
spent = sum(x['cost'] for x in done.values())
env = api._fetch_model_proxy_env('auth')
lock = threading.Lock()


def ask(pair):
    global spent
    for key, digest, body, *_ in pair:
        if key in done:
            continue
        for attempt in range(3):
            with lock:
                if spent >= 1.80:
                    raise RuntimeError('Kaggle budget stop')
            try:
                reply = requests.post(env['MODEL_PROXY_URL']+'/openapi/chat/completions',
                    headers={'Authorization':'Bearer '+env['MODEL_PROXY_API_KEY']},json=body,timeout=90)
                error = reply.status_code if not reply.ok else None
            except requests.RequestException as exc:
                error = type(exc).__name__
            row = dict(key=key,digest=digest,at=time.time(),attempt=attempt)
            if error:
                row.update(error=error)
            else:
                data = reply.json()
                usage = data['usage']
                choice = data['choices'][0]
                text = re.sub(r'<think>.*?</think>', '', choice['message']['content'] or '', flags=re.S).strip()
                row.update(text=text, finish=choice['finish_reason'], model=data.get('model'), usage=usage,
                           cost=sum(usage['cost'].values()) / 1e9)
            with lock:
                print(json.dumps(row), file=out, flush=True)
                if not error:
                    spent += row['cost']
                    done[key] = row
                    if len(done)%40 == 0:
                        print(len(done), round(spent,4), flush=True)
            if not error:
                break
            if error in (400,401,403,404) or attempt==2:
                raise RuntimeError(key,error)
            time.sleep(8*(attempt+1))


with cf.ThreadPoolExecutor(8) as pool:
    jobs = iter(pairs())
    active = {pool.submit(ask,next(jobs)) for _ in range(8)}
    while active:
        finished, active = cf.wait(active,return_when=cf.FIRST_COMPLETED)
        for job in finished:
            job.result()
            if pair := next(jobs,None):
                active.add(pool.submit(ask,pair))
print(len(done),round(spent,6))
