# From: chapter10
# Language: python

#!/usr/bin/env python3
"""
Incident classification and severity assessment
"""

from enum import Enum
from dataclasses import dataclass
from datetime import datetime

class IncidentType(Enum):
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    MALWARE = "malware"
    DDOS = "ddos"
    DATA_BREACH = "data_breach"
    VALIDATOR_COMPROMISE = "validator_compromise"
    SMART_CONTRACT_EXPLOIT = "smart_contract_exploit"
    SOCIAL_ENGINEERING = "social_engineering"
    INSIDER_THREAT = "insider_threat"

class Severity(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class Incident:
    """Incident record"""
    id: str
    type: IncidentType
    severity: Severity
    detected_at: datetime
    description: str
    affected_systems: list
    indicators: list
    status: str = "open"
    
    def calculate_severity(self):
        """Calculate incident severity"""
        score = 0
        
        # Impact factors
        if "validator" in str(self.affected_systems):
            score += 3
        if "database" in str(self.affected_systems):
            score += 2
        if "api" in str(self.affected_systems):
            score += 1
        
        # Type factors
        if self.type in [IncidentType.VALIDATOR_COMPROMISE, 
                        IncidentType.SMART_CONTRACT_EXPLOIT]:
            score += 3
        elif self.type in [IncidentType.DATA_BREACH, 
                          IncidentType.UNAUTHORIZED_ACCESS]:
            score += 2
        
        # Determine severity
        if score >= 6:
            return Severity.CRITICAL
        elif score >= 4:
            return Severity.HIGH
        elif score >= 2:
            return Severity.MEDIUM
        else:
            return Severity.LOW

class IncidentManager:
    """Manage incident lifecycle"""
    
    def __init__(self):
        self.incidents = {}
        self.incident_counter = 1000
    
    def create_incident(self, type, description, affected_systems, indicators):
        """Create new incident"""
        incident_id = f"INC-{self.incident_counter}"
        self.incident_counter += 1
        
        incident = Incident(
            id=incident_id,
            type=type,
            severity=Severity.MEDIUM,  # Initial severity
            detected_at=datetime.now(),
            description=description,
            affected_systems=affected_systems,
            indicators=indicators
        )
        
        # Calculate actual severity
        incident.severity = incident.calculate_severity()
        
        self.incidents[incident_id] = incident
        
        # Trigger response based on severity
        self.trigger_response(incident)
        
        return incident
    
    def trigger_response(self, incident):
        """Trigger appropriate response"""
        if incident.severity == Severity.CRITICAL:
            self.activate_emergency_response(incident)
        elif incident.severity == Severity.HIGH:
            self.activate_urgent_response(incident)
        else:
            self.activate_standard_response(incident)
    
    def activate_emergency_response(self, incident):
        """Activate emergency response (Critical)"""
        print(f"🚨 CRITICAL INCIDENT: {incident.id}")
        print(f"Type: {incident.type.value}")
        print(f"Description: {incident.description}")
        print(f"Affected Systems: {incident.affected_systems}")
        
        # Page entire incident response team
        self.page_team("all", incident)
        
        # Activate war room
        self.create_war_room(incident)
        
        # Notify leadership
        self.notify_leadership(incident)
        
        # Begin containment immediately
        self.begin_containment(incident)
    
    def activate_urgent_response(self, incident):
        """Activate urgent response (High)"""
        print(f"⚠️  HIGH SEVERITY INCIDENT: {incident.id}")
        
        # Page on-call team
        self.page_team("oncall", incident)
        
        # Create incident channel
        self.create_incident_channel(incident)
        
        # Begin investigation
        self.begin_investigation(incident)
    
    def activate_standard_response(self, incident):
        """Activate standard response (Medium/Low)"""
        print(f"ℹ️  INCIDENT: {incident.id}")
        
        # Notify on-call engineer
        self.notify_oncall(incident)
        
        # Create ticket
        self.create_ticket(incident)
    
    def page_team(self, scope, incident):
        """Page incident response team"""
        # Integration with PagerDuty, Opsgenie, etc.
        print(f"Paging {scope} team for {incident.id}")
    
    def create_war_room(self, incident):
        """Create war room for critical incident"""
        # Create Slack channel, Zoom room, etc.
        print(f"War room created for {incident.id}")
    
    def notify_leadership(self, incident):
        """Notify leadership of critical incident"""
        print(f"Leadership notified of {incident.id}")
    
    def begin_containment(self, incident):
        """Begin containment procedures"""
        print(f"Containment initiated for {incident.id}")
    
    def begin_investigation(self, incident):
        """Begin investigation"""
        print(f"Investigation started for {incident.id}")
    
    def notify_oncall(self, incident):
        """Notify on-call engineer"""
        print(f"On-call notified of {incident.id}")
    
    def create_ticket(self, incident):
        """Create incident ticket"""
        print(f"Ticket created for {incident.id}")
    
    def create_incident_channel(self, incident):
        """Create incident communication channel"""
        print(f"Incident channel created for {incident.id}")

# Example usage
if __name__ == '__main__':
    manager = IncidentManager()
    
    # Critical incident: Validator compromise
    incident1 = manager.create_incident(
        type=IncidentType.VALIDATOR_COMPROMISE,
        description="Validator 3 showing unusual signing behavior",
        affected_systems=["validator-3", "consensus"],
        indicators=[
            "Unexpected transactions signed",
            "Unusual network connections to unknown IPs",
            "File integrity violations in /data/validator"
        ]
    )
    
    # High severity: Unauthorized access attempt
    incident2 = manager.create_incident(
        type=IncidentType.UNAUTHORIZED_ACCESS,
        description="Multiple failed SSH attempts from suspicious IP",
        affected_systems=["validator-1", "validator-2"],
        indicators=[
            "50+ failed SSH attempts in 5 minutes",
            "Source IP: 198.51.100.123",
            "Attempting common usernames"
        ]
    )
