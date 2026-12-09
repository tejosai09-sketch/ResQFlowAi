"""Inventory Agent: identifies suppliers and checks available essential supplies."""


class InventoryAgent:
    agent_id = "inventory-agent"
    name = "Inventory Agent"

    def run(self, state: dict) -> dict:
        inventory = state.get("inventory", [])
        low_items = []
        for item in inventory:
            ratio = item.get("available", 0) / max(1, item.get("target", 1))
            if ratio < 0.65:
                item["status"] = "LOW"
                low_items.append(item["item"])
            elif ratio < 0.80:
                item["status"] = "MODERATE"
            else:
                item["status"] = "HEALTHY"

        suppliers = state.get("suppliers", [])
        low_summary = ", ".join(low_items) if low_items else "all categories nominal"
        return {
            "agent_id": self.agent_id,
            "status": "ACTIVE",
            "health": "SUCCESS",
            "current_activity": f"Auditing {len(inventory)} supply categories across {len(suppliers)} depots",
            "latest_output": f"Stock check complete: {low_summary}.",
            "level": "WARN" if low_items else "INFO",
            "log_message": f"Inventory audit across {len(suppliers)} suppliers: {low_summary}.",
        }
