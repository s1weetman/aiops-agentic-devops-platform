from pprint import pprint
from app.agents.infra_discovery_agent import discover_infrastructure


if __name__ == "__main__":
    result = discover_infrastructure("claims-api")

    print("Infrastructure Discovery Result")
    print("-------------------------------")
    pprint(result)
