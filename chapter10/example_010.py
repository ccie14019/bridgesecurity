# From: chapter10
# Language: python

#!/usr/bin/env python3
"""
Automated post-incident analysis
"""

import json
from datetime import datetime, timedelta
from collections import defaultdict

class PostIncidentAnalyzer:
    """Analyze incident for lessons learned"""
    
    def __init__(self, incident_id):
        self.incident_id = incident_id
        self.incident_data = self.load_incident_data()
    
    def load_incident_data(self):
        """Load incident data"""
        with open(f'/opt/incident-response/incidents/{self.incident_id}.json', 'r') as f:
            return json.load(f)
    
    def analyze_timeline(self):
        """Analyze incident timeline"""
        events = self.incident_data['timeline']
        
        # Calculate key metrics
        detected_at = datetime.fromisoformat(events[0]['timestamp'])
        contained_at = None
        resolved_at = None
        
        for event in events:
            if 'contained' in event['description'].lower():
                contained_at = datetime.fromisoformat(event['timestamp'])
            if 'resolved' in event['description'].lower():
                resolved_at = datetime.fromisoformat(event['timestamp'])
        
        metrics = {
            'time_to_detect': 'N/A',  # Would need attack start time
            'time_to_contain': (contained_at - detected_at).total_seconds() / 60 if contained_at else None,
            'time_to_resolve': (resolved_at - detected_at).total_seconds() / 3600 if resolved_at else None,
        }
        
        return metrics
    
    def analyze_response_effectiveness(self):
        """Analyze response effectiveness"""
        actions = self.incident_data.get('actions_taken', [])
        
        effectiveness = {
            'total_actions': len(actions),
            'automated_actions': sum(1 for a in actions if a.get('automated', False)),
            'manual_actions': sum(1 for a in actions if not a.get('automated', False)),
            'failed_actions': sum(1 for a in actions if a.get('status') == 'failed'),
        }
        
        effectiveness['automation_rate'] = (
            effectiveness['automated_actions'] / effectiveness['total_actions'] * 100
            if effectiveness['total_actions'] > 0 else 0
        )
        
        return effectiveness
    
    def identify_gaps(self):
        """Identify security gaps"""
        gaps = []
        
        # Analyze root cause
        root_cause = self.incident_data.get('root_cause', {})
        
        if 'ssh_key' in root_cause.get('description', '').lower():
            gaps.append({
                'category': 'Access Control',
                'issue': 'SSH key management inadequate',
                'recommendation': 'Implement HSM for key storage'
            })
        
        if 'malware' in root_cause.get('description', '').lower():
            gaps.append({
                'category': 'Endpoint Security',
                'issue': 'Endpoint protection insufficient',
                'recommendation': 'Deploy EDR on all endpoints'
            })
        
        # Analyze detection
        if self.incident_data.get('detection_method') == 'manual':
            gaps.append({
                'category': 'Detection',
                'issue': 'Manual detection - should be automated',
                'recommendation': 'Enhance automated monitoring'
            })
        
        return gaps
    
    def calculate_cost(self):
        """Calculate incident cost"""
        costs = {
            'direct_response': 0,
            'downtime': 0,
            'reputation': 0,
            'remediation': 0,
        }
        
        # Direct response costs
        duration_hours = self.incident_data.get('duration_hours', 0)
        team_size = self.incident_data.get('team_size', 5)
        hourly_rate = 150  # Average hourly rate
        
        costs['direct_response'] = duration_hours * team_size * hourly_rate
        
        # Downtime costs
        if self.incident_data.get('downtime_hours', 0) > 0:
            revenue_per_hour = 10000  # Estimated
            costs['downtime'] = self.incident_data['downtime_hours'] * revenue_per_hour
        
        # Remediation costs
        costs['remediation'] = self.incident_data.get('remediation_cost', 0)
        
        costs['total'] = sum(costs.values())
        
        return costs
    
    def generate_report(self):
        """Generate post-incident report"""
        print(f"\n{'='*60}")
        print(f"Post-Incident Analysis: {self.incident_id}")
        print(f"{'='*60}\n")
        
        # Timeline analysis
        print("Timeline Metrics:")
        metrics = self.analyze_timeline()
        for metric, value in metrics.items():
            if value is not None:
                print(f"  {metric}: {value:.1f} {'minutes' if 'contain' in metric else 'hours'}")
        print()
        
        # Response effectiveness
        print("Response Effectiveness:")
        effectiveness = self.analyze_response_effectiveness()
        for metric, value in effectiveness.items():
            print(f"  {metric}: {value}")
        print()
        
        # Security gaps
        print("Security Gaps Identified:")
        gaps = self.identify_gaps()
        for i, gap in enumerate(gaps, 1):
            print(f"  {i}. {gap['category']}: {gap['issue']}")
            print(f"     Recommendation: {gap['recommendation']}")
        print()
        
        # Cost analysis
        print("Cost Analysis:")
        costs = self.calculate_cost()
        for category, cost in costs.items():
            print(f"  {category}: ${cost:,.2f}")
        print()
        
        # Recommendations
        print("Recommendations:")
        print("  Immediate:")
        print("    - Rotate all affected credentials")
        print("    - Patch identified vulnerabilities")
        print("    - Update monitoring rules")
        print()
        print("  Short-term:")
        for gap in gaps:
            print(f"    - {gap['recommendation']}")
        print()
        print("  Long-term:")
        print("    - Conduct security architecture review")
        print("    - Implement additional defense layers")
        print("    - Regular incident response drills")
        print()

# Example usage
if __name__ == '__main__':
    analyzer = PostIncidentAnalyzer('INC-1001')
    analyzer.generate_report()
