"""
Configuration loader for YAML files.
Loads and validates system configuration.
"""

import yaml
from pathlib import Path
from typing import Dict, Any
import os
import re
import logging

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Loads and validates YAML configuration files."""
    
    def __init__(self, config_dir: str = 'config'):
        """
        Initialize config loader.
        
        Args:
            config_dir: Directory containing config files
        """
        self.config_dir = Path(config_dir)
        
        if not self.config_dir.exists():
            raise FileNotFoundError(f"Config directory not found: {config_dir}")
    
    def load(self) -> Dict[str, Any]:
        """
        Load all configuration files.
        
        Returns:
            Combined configuration dictionary
        """
        config = {}
        
        # Load brands config
        brands_path = self.config_dir / 'brands.yaml'
        if brands_path.exists():
            config['brands'] = self._load_yaml(brands_path)
            logger.info(f"Loaded brands config: {brands_path}")
        else:
            raise FileNotFoundError(f"brands.yaml not found in {self.config_dir}")
        
        # Load sources config - support both combined and split files
        sources_path = self.config_dir / 'sources.yaml'
        sources_free_path = self.config_dir / 'sources_free.yaml'
        sources_paid_path = self.config_dir / 'sources_paid.yaml'
        
        if sources_free_path.exists() and sources_paid_path.exists():
            # Use split configuration (preferred)
            free_sources = self._load_yaml(sources_free_path)
            paid_sources = self._load_yaml(sources_paid_path)
            
            config['sources'] = {
                'data_sources': {
                    'free_sources': free_sources.get('free_sources', {}),
                    'paid_sources': paid_sources.get('paid_sources', {})
                }
            }
            logger.info(f"Loaded split sources config: {sources_free_path} + {sources_paid_path}")
        
        elif sources_path.exists():
            # Use combined configuration (legacy support)
            config['sources'] = self._load_yaml(sources_path)
            logger.info(f"Loaded combined sources config: {sources_path}")
        
        else:
            raise FileNotFoundError(
                f"No sources configuration found. Need either:\n"
                f"  - {sources_free_path} + {sources_paid_path} (recommended), or\n"
                f"  - {sources_path} (legacy)"
            )
        
        # Load KPIs config
        kpis_path = self.config_dir / 'kpis.yaml'
        if kpis_path.exists():
            config['kpis'] = self._load_yaml(kpis_path)
            logger.info(f"Loaded KPIs config: {kpis_path}")
        
        # Substitute environment variables
        config = self._substitute_env_vars(config)
        
        return config
    
    def _load_yaml(self, filepath: Path) -> Dict[str, Any]:
        """Load a single YAML file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def _substitute_env_vars(self, config: Any) -> Any:
        """
        Recursively substitute environment variables in config.
        Supports ${VAR_NAME} syntax.
        """
        if isinstance(config, dict):
            return {k: self._substitute_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._substitute_env_vars(item) for item in config]
        elif isinstance(config, str):
            # Find ${VAR_NAME} patterns
            pattern = r'\$\{([^}]+)\}'
            matches = re.findall(pattern, config)
            
            for var_name in matches:
                env_value = os.getenv(var_name, '')
                config = config.replace(f'${{{var_name}}}', env_value)
            
            return config
        else:
            return config
    
    def validate(self, config: Dict[str, Any]) -> bool:
        """
        Validate configuration structure.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            True if valid, raises ValueError if invalid
        """
        # Check required top-level keys
        required_keys = ['brands', 'sources']
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Missing required config section: {key}")
        
        # Validate brands config
        brands = config['brands']
        
        # Support both single-brand (monitored_brand) and legacy (primary_brand)
        if 'monitored_brand' in brands:
            brand_key = 'monitored_brand'
        elif 'primary_brand' in brands:
            brand_key = 'primary_brand'
        else:
            raise ValueError("brands.yaml must define 'monitored_brand' (or 'primary_brand' for legacy)")
        
        if 'name' not in brands[brand_key]:
            raise ValueError(f"{brand_key} must have 'name' field")
        
        # Validate sources config
        sources = config['sources']
        if 'data_sources' not in sources:
            raise ValueError("sources.yaml must define 'data_sources'")
        
        enabled_sources = [
            name for name, cfg in sources['data_sources'].items()
            if cfg.get('enabled', True) and not cfg.get('deprecated', False)
        ]
        
        if not enabled_sources:
            logger.warning("No enabled data sources found")
        
        logger.info(f"Configuration validated: {len(enabled_sources)} enabled sources")
        return True