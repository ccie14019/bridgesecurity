# From: chapter10
# Language: python

#!/usr/bin/env python3
"""
Incident communication manager
"""

import requests
from datetime import datetime

class CommunicationManager:
    """Manage incident communications"""
    
    def __init__(self, incident_id):
        self.incident_id = incident_id
        self.slack_webhook = "https://hooks.slack.com/services/YOUR/WEBHOOK/URL"
        self.email_api = "https://api.sendgrid.com/v3/mail/send"
    
    def send_initial_notification(self, incident):
        """Send initial incident notification"""
        message = f"""
🚨 INCIDENT ALERT

Incident ID: {incident.id}
Type: {incident.type.value}
Severity: {incident.severity.name}
Detected: {incident.detected_at}

Description: {incident.description}

Affected Systems: {', '.join(incident.affected_systems)}

Incident Response Team has been activated.
War room: #incident-{incident.id.lower()}
        """
        
        self.send_slack_message(message)
        self.send_email(
            to=['leadership@bridge.example.com'],
            subject=f'INCIDENT: {incident.id} - {incident.type.value}',
            body=message
        )
    
    def send_status_update(self, status, details):
        """Send status update"""
        message = f"""
📊 INCIDENT UPDATE: {self.incident_id}

Status: {status}
Time: {datetime.now()}

{details}
        """
        
        self.send_slack_message(message)
    
    def send_resolution_notification(self, resolution_details):
        """Send incident resolution notification"""
        message = f"""
✅ INCIDENT RESOLVED: {self.incident_id}

Resolution Time: {datetime.now()}

{resolution_details}

Post-incident review scheduled for tomorrow.
        """
        
        self.send_slack_message(message)
        self.send_email(
            to=['leadership@bridge.example.com', 'team@bridge.example.com'],
            subject=f'RESOLVED: {self.incident_id}',
            body=message
        )
    
    def send_slack_message(self, message):
        """Send message to Slack"""
        payload = {'text': message}
        requests.post(self.slack_webhook, json=payload)
    
    def send_email(self, to, subject, body):
        """Send email notification"""
        # Implementation depends on email service
        pass

# Example usage
if __name__ == '__main__':
    from incident_manager import Incident, IncidentType, Severity
    
    incident = Incident(
        id='INC-1001',
        type=IncidentType.VALIDATOR_COMPROMISE,
        severity=Severity.CRITICAL,
        detected_at=datetime.now(),
        description='Validator 3 showing unusual behavior',
        affected_systems=['validator-3'],
        indicators=['Unusual signing patterns']
    )
    
    comms = CommunicationManager(incident.id)
    comms.send_initial_notification(incident)
