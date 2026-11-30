"""Fetch public primary sources with durable status, hashes and failed responses."""
import argparse
import requests
from common import BASE, sha, utc, write_json


def fetch(name, url):
    path = BASE / 'sources' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    receipt = dict(url=url, retrieved_utc=utc())
    try:
        r = requests.get(url, timeout=(20, 120))
        with path.open('xb') as out:
            out.write(r.content)
        receipt.update(status=r.status_code, bytes=len(r.content), sha256=sha(path),
                       content_type=r.headers.get('Content-Type'), final_url=r.url)
    except requests.RequestException as e:
        receipt['error'] = str(e)
    write_json(path.with_name(path.name+'.receipt.json'),receipt)
    print(name, receipt.get('status'), receipt.get('bytes'), flush=True)
    return receipt


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('name');p.add_argument('url');a=p.parse_args()
    fetch(a.name,a.url)
