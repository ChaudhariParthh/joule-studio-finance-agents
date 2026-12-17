import argparse
import json
from .core import run_agent

def main():
    p=argparse.ArgumentParser(description='Run a synthetic read-only finance review')
    p.add_argument('agent',choices=['billing','closing'])
    p.add_argument('prompt')
    p.add_argument('--customer')
    p.add_argument('--entity')
    p.add_argument('--model',action='store_true')
    a=p.parse_args()
    print(json.dumps(run_agent(a.agent,a.prompt,a.customer,a.entity,a.model),indent=2,ensure_ascii=False))
if __name__=='__main__': main()
