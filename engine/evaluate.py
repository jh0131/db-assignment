import csv
import gzip
import math

from .utils import (
    db,
    mean,
    get_sql,
)
from .constants import DATA_ROOT


def evaluate():
    uindex2aiindex = {}
    with gzip.open(DATA_ROOT / 'test.csv.gz', 'rt') as stream:
        reader = csv.reader(stream)
        for uindex, iindex in reader:
            uindex2aiindex[int(uindex)] = int(iindex)
    uindex2riindices = {}
    with db() as cursor:
        cursor.execute(get_sql('fetch'))
        for uindex, iindex in cursor:
            if uindex not in uindex2riindices:
                uindex2riindices[int(uindex)] = []
            uindex2riindices[int(uindex)].append(int(iindex))
    scores = []
    for uindex, riindices in uindex2riindices.items():
        if int(uindex) not in uindex2aiindex:
            continue
        aiindex = uindex2aiindex[int(uindex)]
        riindices = riindices[:100]
        score = 0.0
        for i, riindex in enumerate(riindices, start=1):
            if riindex == aiindex:
                score += 1.0 / math.log2(i + 1)
                break
        scores.append(score)
    print(f"score: {mean(scores):.4f}")


if __name__ == '__main__':
    evaluate()
