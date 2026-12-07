//! Native launcher integration point for Proton Control.
//! Kept separate until the Python service lifecycle and Termux packaging are tested.
use std::env;

pub fn control_url() -> String {
    let port = env::var("PROTON_CONTROL_PORT").unwrap_or_else(|_| "8787".to_string());
    format!("http://127.0.0.1:{port}")
}
