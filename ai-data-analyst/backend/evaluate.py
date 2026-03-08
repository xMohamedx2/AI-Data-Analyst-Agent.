import asyncio
from evaluation.eval_runner import run_eval, EVAL_CASES
from data_engine.loader import save_upload

async def main():
    print("Testing end-to-end AI Agent Evaluation...")
    print("-" * 50)
    
    # Select first case
    case = EVAL_CASES[0]
    
    # 1. Simulate upload
    with open(case.file_path, "rb") as f:
        file_bytes = f.read()
    file_id = save_upload(file_bytes, case.file_path)
    print(f"Uploaded {case.file_path} -> id: {file_id}")
    
    # 2. Run eval
    result = await run_eval(case, file_id)
    
    # 3. Print
    print(f"\nEval Case: {result['case']}")
    print(f"Question: {result['question']}")
    print(f"Score: {result['score']} / {result['max_score']} ({result['pct']}%)")
    for d in result['details']:
        print(f"  {d}")
    print(f"Preview: {result['response_preview']}")

asyncio.run(main())
