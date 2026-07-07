"""
Authentication helper: loads the YAML credentials config and returns a
ready-to-use streamlit-authenticator instance.

Author: Bhanu Jai Chandu
"""
import yaml
import streamlit_authenticator as stauth

from src import config


def load_authenticator() -> stauth.Authenticate:
    with open(config.AUTH_CONFIG_PATH) as f:
        auth_cfg = yaml.safe_load(f)

    return stauth.Authenticate(
        auth_cfg["credentials"],
        auth_cfg["cookie"]["name"],
        auth_cfg["cookie"]["key"],
        auth_cfg["cookie"]["expiry_days"],
    )
