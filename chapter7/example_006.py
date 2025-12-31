# From: chapter7
# Language: python

# Example: Regional data routing

class RegionalDataRouter:
    """Route data to appropriate region based on compliance"""
    
    REGIONS = {
        'EU': ['DE', 'FR', 'IT', 'ES', 'NL', 'BE', 'AT', 'IE', 'UK'],
        'US': ['US'],
        'APAC': ['SG', 'JP', 'AU', 'KR', 'IN'],
        'LATAM': ['BR', 'MX', 'AR', 'CL'],
    }
    
    def get_region_for_country(self, country_code):
        """Determine region for country"""
        for region, countries in self.REGIONS.items():
            if country_code in countries:
                return region
        return 'US'  # Default
    
    def get_validator_endpoint(self, country_code):
        """Get validator endpoint for user's country"""
        region = self.get_region_for_country(country_code)
        
        endpoints = {
            'EU': 'https://eu.bridge.example.com',
            'US': 'https://us.bridge.example.com',
            'APAC': 'https://apac.bridge.example.com',
            'LATAM': 'https://latam.bridge.example.com',
        }
        
        return endpoints.get(region, endpoints['US'])
