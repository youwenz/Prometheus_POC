import os
os.environ['CURL_CA_BUNDLE'] = ''
os.environ['PYTHONHTTPSVERIFY'] = '0'
import litellm

litellm.ssl_verify = False
import time
import sys
from jvm_qa_crew.crew import JvmQaCrew
from jvm_qa_crew.settings import ACTIVE_LLM, PROMETHEUS_CONFIG, CREW_CONFIG

def run():
    """Run single investigation via CLI"""
    print(f"## 🚀 Agentic SRE Investigation (LLM: {ACTIVE_LLM})")
    print(f"## 🔗 Prometheus: {PROMETHEUS_CONFIG['url']}")
    print("-" * 60)

    symptom = input("\nWhat issue are you seeing? ").strip()
    if not symptom:
        print("❌ No symptom provided. Exiting.")
        return

    try:
        print(f"\n🔍 Investigating: '{symptom}'...\n")
        crew = JvmQaCrew().crew()
        result = crew.kickoff(inputs={"user_symptom": symptom})

        print("\n\n" + "=" * 70)
        print("📋 FINAL SRE REPORT")
        print("=" * 70)
        print(result.raw if hasattr(result, 'raw') else result)
        print("=" * 70)

    except KeyboardInterrupt:
        print("\n⚠️  Investigation interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during execution: {type(e).__name__}: {e}")
        if CREW_CONFIG["verbose"]:
            import traceback
            traceback.print_exc()
        sys.exit(1)

def monitor(interval_seconds=300):
    """Autonomous monitoring mode - runs investigations periodically"""
    print(f"## 🔄 Starting Autonomous JVM Reliability Monitor")
    print(f"## ⏱️  Check interval: {interval_seconds}s")
    print(f"## 🤖 LLM: {ACTIVE_LLM}")
    print("-" * 60)

    crew_instance = JvmQaCrew()

    while True:
        try:
            print(f"\n[{time.strftime('%H:%M:%S')}] 🔍 Running anomaly detection...")

            result = crew_instance.crew().kickoff(
                inputs={"user_symptom": "auto-detect anomalies in JVM and database metrics"}
            )

            print("\n\n" + "=" * 70)
            print("📋 MONITORING SRE REPORT")
            print("=" * 70)
            print(result.raw if hasattr(result, 'raw') else result)
            print("=" * 70)

        except KeyboardInterrupt:
            print("\n⚠️  Monitoring stopped by user")
            break
        except Exception as e:
            print(f"❌ Monitoring error: {type(e).__name__}: {e}")
        finally:
            print(f"⏳ Next check in {interval_seconds}s...")
            time.sleep(interval_seconds)

if __name__ == "__main__":
    run()