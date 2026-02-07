import os
import time
from kubernetes import client, config, watch
from ai_engine import analyze_error

# Load config: try in-cluster first, fall back to local (kubeconfig)
try:
    config.load_incluster_config()
    print("✅ Loaded in-cluster config")
except:
    config.load_kube_config()
    print("✅ Loaded local kubeconfig")

v1 = client.CoreV1Api()
w = watch.Watch()

print("🚀 Kubemate has started. Watching for 'Warning' events...")

def process_event(event):
    # Filter only for Pod errors
    obj = event['object'].involved_object
    if obj.kind != "Pod":
        return

    pod_name = obj.name
    namespace = obj.namespace
    reason = event['object'].reason
    message = event['object'].message

    print(f"⚠️  Detected {reason} in {pod_name} ({namespace})")

    # Fetch logs for context
    try:
        logs = v1.read_namespaced_pod_log(name=pod_name, namespace=namespace, tail_lines=20)
    except Exception:
        logs = "No logs available (Pod might be crashing too fast)."

    # Send to AI Engine
    analysis = analyze_error(pod_name, reason, message, logs)
    
    # OUTPUT: For now, we print. Later, you can send this to Slack/OpsMate.
    print(f"\n🤖 AI ANALYSIS:\n{analysis}\n{'-'*40}")

# Main Loop
for event in w.stream(v1.list_event_for_all_namespaces):
    # Only react to Warnings (CrashLoopBackOff, Failed, Unhealthy)
    if event['object'].type == "Warning":
        process_event(event)