use serde::{Deserialize, Serialize};
use std::sync::Mutex;
use tauri::{Manager, State};

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct AppSettings {
    pub ai_patterns_enabled: bool,
    pub ai_indicators_enabled: bool,
    pub sentiment_enabled: bool,
    pub selected_symbol: String,
    pub selected_interval: String,
}

impl Default for AppSettings {
    fn default() -> Self {
        Self {
            ai_patterns_enabled: true,
            ai_indicators_enabled: true,
            sentiment_enabled: true,
            selected_symbol: "AAPL".to_string(),
            selected_interval: "1".to_string(),
        }
    }
}

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct SymbolData {
    pub symbol: String,
    pub name: String,
    pub price: f64,
    pub change: f64,
    pub change_percent: f64,
}

pub struct AppState {
    pub settings: Mutex<AppSettings>,
    pub connected: Mutex<bool>,
    pub sidecar_pid: Mutex<Option<u32>>,
}

impl Default for AppState {
    fn default() -> Self {
        Self {
            settings: Mutex::new(AppSettings::default()),
            connected: Mutex::new(false),
            sidecar_pid: Mutex::new(None),
        }
    }
}

#[tauri::command]
pub fn get_settings(state: State<'_, AppState>) -> Result<AppSettings, String> {
    let settings = state.settings.lock().map_err(|e| e.to_string())?;
    Ok(settings.clone())
}

#[tauri::command]
pub fn update_settings(state: State<'_, AppState>, new_settings: AppSettings) -> Result<(), String> {
    let mut settings = state.settings.lock().map_err(|e| e.to_string())?;
    *settings = new_settings;
    Ok(())
}

#[tauri::command]
pub fn get_connection_status(state: State<'_, AppState>) -> Result<bool, String> {
    let connected = state.connected.lock().map_err(|e| e.to_string())?;
    Ok(*connected)
}

#[tauri::command]
pub fn set_connection_status(state: State<'_, AppState>, status: bool) -> Result<(), String> {
    let mut connected = state.connected.lock().map_err(|e| e.to_string())?;
    *connected = status;
    Ok(())
}

#[tauri::command]
pub fn set_sidecar_pid(state: State<'_, AppState>, pid: Option<u32>) -> Result<(), String> {
    let mut sidecar_pid = state.sidecar_pid.lock().map_err(|e| e.to_string())?;
    *sidecar_pid = pid;
    Ok(())
}

#[tauri::command]
pub fn get_sidecar_pid(state: State<'_, AppState>) -> Result<Option<u32>, String> {
    let sidecar_pid = state.sidecar_pid.lock().map_err(|e| e.to_string())?;
    Ok(*sidecar_pid)
}

#[tauri::command]
pub fn log_message(level: String, message: String) {
    match level.as_str() {
        "error" => log::error!("[Frontend] {}", message),
        "warn" => log::warn!("[Frontend] {}", message),
        "info" => log::info!("[Frontend] {}", message),
        "debug" => log::debug!("[Frontend] {}", message),
        _ => log::info!("[Frontend] {}", message),
    }
}
