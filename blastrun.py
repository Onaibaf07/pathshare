"""Addendum 8, section 4: megablast of patent sequences (200 nt or more) against the public records of the same virus group.
Runs in the environment that holds BLAST+. Output: blast/<group>.tsv (query, subject, identity, alignment length, query length, bit score)."""
import json, os, subprocess, sys, shutil
def run(g):
    out = f'blast/{g}.tsv'
    if os.path.exists(out) or not (os.path.exists(f'pat/{g}.jsonl') and os.path.exists(f'seq/{g}.fna')): return
    os.makedirs('blast/tmp', exist_ok=True); q = f'blast/tmp/{g}.q.fna'; n = 0
    with open(q, 'w') as f:
        for l in open(f'pat/{g}.jsonl'):
            x = json.loads(l)
            if len(x['seq']) >= 200 and x.get('office'): f.write(f">{x['acc']}\n{x['seq']}\n"); n += 1
    if n:
        db = f'blast/tmp/{g}.db'
        subprocess.run(['makeblastdb', '-in', f'seq/{g}.fna', '-dbtype', 'nucl', '-out', db], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(['blastn', '-task', 'megablast', '-query', q, '-db', db, '-perc_identity', '99', '-evalue', '1e-20', '-max_target_seqs', '500',
                        '-num_threads', '2', '-outfmt', '6 qseqid sseqid pident length qlen bitscore', '-out', out + '.t'], check=True)
        for e in ('.nhr', '.nin', '.nsq', '.ndb', '.not', '.ntf', '.nto', '.njs'):
            for k in [db + e] + [f'{db}.{i:02d}{e}' for i in range(20)]:
                if os.path.exists(k): os.remove(k)
    else: open(out + '.t', 'w').close()
    os.rename(out + '.t', out); print('BLAST', g, 'queries', n, 'hits', sum(1 for _ in open(out)), flush=True)
if __name__ == '__main__':
    assert shutil.which('blastn'), 'BLAST+ not on PATH'
    for g in sys.argv[1:]: run(g)
    print('BLAST PASS DONE', flush=True)
