# From: chapter2
# Language: python

class ConfigurationManager:
    def __init__(self, validators):
        self.validators = validators
        self.baseline_config = self.load_baseline()
        
    def audit_validator(self, validator):
        """Audit validator configuration"""
        current_config = validator.get_config()
        differences = self.compare_configs(self.baseline_config, current_config)
        
        if differences:
            logger.warning(f"Configuration drift detected on {validator.id}")
            for diff in differences:
                logger.warning(f"  {diff}")
                
        return len(differences) == 0
        
    def audit_all(self):
        """Audit all validators"""
        results = {}
        for validator in self.validators:
            results[validator.id] = self.audit_validator(validator)
        return results
