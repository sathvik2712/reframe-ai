import csv
import json
import time
import random
import os
from datetime import datetime, timezone
from agent import run_agent

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

CSV_FILE = os.path.join(OUTPUT_DIR, "simulation_dataset.csv")
JSON_FILE = os.path.join(OUTPUT_DIR, "simulation_dataset.json")

FIELDNAMES = [
    "session_id", "agent_id",
    "vector_decision_speed", "vector_information_need", "vector_visual_preference",
    "vector_price_sensitivity", "vector_trust_requirement", "vector_session_depth",
    "vector_exploration_style",
    "actual_persona", "inferred_persona", "inference_confidence",
    "ui_variant_served", "converted", "session_duration_ms",
    "pages_visited", "total_events", "drop_off_page",
    "add_to_cart_count", "search_used", "filter_used", "compare_used", "reviews_read",
    "batch_number", "timestamp"
]

def run_batch(total_agents=100, batch_size=10, start_from=1):
    print(f"\n{'='*60}")
    print(f"  Reframe.ai Agent Simulation Engine")
    print(f"  Total agents: {total_agents} | Batch size: {batch_size}")
    print(f"{'='*60}\n")

    all_records = []
    batch_number = 1
    success_count = 0
    fail_count = 0
    convert_count = 0

    # Write CSV header
    write_header = not os.path.exists(CSV_FILE) or start_from == 1
    csv_file = open(CSV_FILE, "w" if start_from == 1 else "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(csv_file, fieldnames=FIELDNAMES)
    if write_header:
        writer.writeheader()

    start_time = time.time()

    for agent_id in range(start_from, total_agents + 1):
        # Batch tracking
        if (agent_id - start_from) % batch_size == 0 and agent_id > start_from:
            batch_number += 1
            elapsed = time.time() - start_time
            rate = (agent_id - start_from) / elapsed
            remaining = (total_agents - agent_id) / rate if rate > 0 else 0
            print(f"\n  📦 Batch {batch_number} | Completed: {agent_id-1}/{total_agents} | "
                  f"Rate: {rate:.1f}/min | ETA: {remaining/60:.1f}min | "
                  f"Conversions: {convert_count} ({convert_count/(agent_id-1)*100:.1f}%)\n")

        try:
            # Run agent (quiet mode for batch)
            record = run_agent(agent_id=agent_id, verbose=False)
            record["batch_number"] = batch_number

            # Save to CSV
            writer.writerow(record)
            csv_file.flush()

            # Track stats
            all_records.append(record)
            success_count += 1
            if record["converted"]:
                convert_count += 1

            # Console output
            status = "✅ CONVERTED" if record["converted"] else "❌ bounced  "
            print(f"  Agent {agent_id:04d} | {record['actual_persona']:<12} → "
                  f"{record['inferred_persona']:<12} ({record['inference_confidence']}) | "
                  f"Pages: {record['pages_visited']} | Events: {record['total_events']} | {status}")

            # Small delay to avoid hammering Ollama
            time.sleep(0.2)

        except Exception as e:
            fail_count += 1
            print(f"  Agent {agent_id:04d} | ❌ FAILED: {e}")
            continue

    csv_file.close()

    # Save JSON
    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(all_records, f, indent=2, default=str)

    # Final summary
    elapsed = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"  SIMULATION COMPLETE")
    print(f"{'='*60}")
    print(f"  Total agents:    {total_agents}")
    print(f"  Successful:      {success_count}")
    print(f"  Failed:          {fail_count}")
    print(f"  Conversions:     {convert_count} ({convert_count/success_count*100:.1f}%)")
    print(f"  Time elapsed:    {elapsed/60:.1f} minutes")
    print(f"  CSV saved to:    {CSV_FILE}")
    print(f"  JSON saved to:   {JSON_FILE}")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    # Start with 10 agents to validate, then scale up
    run_batch(total_agents=100, batch_size=10)