"""Offline selection, based on the CSV of tests. No inputs to the synthesizer."""
from pathlib import Path
import csv, json
root=Path(__file__).resolve().parent
ref=json.loads((root/'summary.json').read_text(encoding='utf-8'))
def passed(row):
    # Deliberately favor conversation in A and D and allow a slightly brighter upper end.
    fmin=round(ref['A3']['f0'])
    fmax=round(ref['B3']['f0']*1.10)
    low=round(ref['A1']['rate'],1)
    high=round(ref['D1']['rate']+.08,2)
    return (int(row['wrong'])==0 and float(row['south'])>=.90
        and fmin<=float(row['f0'])<=fmax and low<=float(row['rate'])<=high
        and round(ref['A2']['st'])<=float(row['st'])<=round(ref['C1']['st']))
if __name__=='__main__':
    with open(root/'screen.csv',encoding='utf-8-sig') as f:
        first=[r for r in csv.DictReader(f) if r['id'].endswith('_0_0')]
    print([r['id'] for r in first if passed(r)],'/',len(first))
