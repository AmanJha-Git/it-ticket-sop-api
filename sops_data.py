SAMPLE_SOPS = [
    {
        "id": "SOP-101",
        "topic": "Device Compliance & Sync Failure",
        "symptoms": "device not compliant, sync failed, policy update stuck, mdm error",
        "steps": [
            "Verify network connectivity and time/date synchronization on the workstation.",
            "Trigger a manual policy/configuration sync from the management client.",
            "Check agent service status and restart the management service if hung.",
            "Confirm compliance status updates after a fresh sync cycle."
        ],
        "checklist": [
            "User notified and issue logged",
            "Service restart performed if needed",
            "Compliance verified post-sync"
        ]
    },
    {
        "id": "SOP-102",
        "topic": "Wired LAN / Switch Port Connectivity Issue",
        "symptoms": "no internet on ethernet, lan cable disconnected, link down, dhcp timeout, port error",
        "steps": [
            "Check physical cable seating and inspect link LEDs on the wall jack/endpoint.",
            "Test with a known-good patch cable or alternate port if available.",
            "Renew IP configuration (DHCP) and verify gateway reachability.",
            "Escalate to Network/Hub team with port/switch details if physical/link issue persists."
        ],
        "checklist": [
            "Physical layer and cable checked",
            "IP/DHCP status verified",
            "Network team escalation notes recorded if unresolved"
        ]
    },
    {
        "id": "SOP-103",
        "topic": "Software Package Deployment / Installation Failure",
        "symptoms": "package install failed, deployment error, exit code non-zero, installer stuck",
        "steps": [
            "Check available disk space and pending system reboot requirements.",
            "Review installer/deployment logs for specific error codes.",
            "Clear stuck installer processes or stale cache files safely.",
            "Re-run the deployment package and verify application launch."
        ],
        "checklist": [
            "Disk space and reboot state checked",
            "Error code captured in ticket",
            "App functionality verified after install"
        ]
    }
]