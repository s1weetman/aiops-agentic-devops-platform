from app.agents.log_analysis_agent import analyze_deployment_logs


if __name__ == "__main__":
    result = analyze_deployment_logs()

    print("Log Analysis Result")
    print("-------------------")
    print(f"Likely Cause: {result['likely_cause']}")
    print(f"Confidence: {result['confidence']}")
    print("")
    print("Evidence:")

    for line in result["evidence"]:
        print(f"- {line}")
