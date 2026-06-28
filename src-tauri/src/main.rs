#![cfg_attr(
    all(not(debug_assertions), target_os = "windows"),
    windows_subsystem = "windows"
)]

use ai_trading_desktop_lib::{
    get_connection_status, get_settings, get_sidecar_pid, log_message, set_connection_status,
    set_sidecar_pid, update_settings, AppState,
};
use log::info;
use std::process::Command;
use tauri::Manager;

fn main() {
    env_logger::Builder::from_env(env_logger::Env::default().default_filter_or("info")).init();
    info!("Starting AI Trading Desktop application");

    tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
            get_settings,
            update_settings,
            get_connection_status,
            set_connection_status,
            get_sidecar_pid,
            set_sidecar_pid,
            log_message,
            start_sidecar,
            stop_sidecar,
        ])
        .setup(|app| {
            info!("Application setup complete");
            
            #[cfg(debug_assertions)]
            {
                let window = app.get_webview_window("main").unwrap();
                window.open_devtools();
            }
            
            Ok(())
        })
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { .. } = event {
                info!("Window close requested, shutting down sidecar if running");
                let state = window.state::<AppState>();
                if let Ok(pid) = state.sidecar_pid.lock() {
                    if let Some(pid) = *pid {
                        info!("Killing sidecar process with PID: {}", pid);
                        #[cfg(windows)]
                        {
                            let _ = Command::new("taskkill").args(["/PID", &pid.to_string()]).spawn();
                        }
                        #[cfg(not(windows))]
                        {
                            let _ = Command::new("kill").arg(pid.to_string()).spawn();
                        }
                    }
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

#[tauri::command]
async fn start_sidecar(app: tauri::AppHandle) -> Result<u32, String> {
    use tauri::Manager;
    
    info!("Starting Python sidecar process");
    
    let sidecar_path = app.path().resource_dir()
        .map_err(|e| e.to_string())?
        .join("sidecar")
        .join("server");
    
    let python_sidecar = if sidecar_path.exists() {
        sidecar_path
    } else {
        std::path::PathBuf::from("./sidecar/server")
    };
    
    let state = app.state::<AppState>();
    let mut pid_lock = state.sidecar_pid.lock().map_err(|e| e.to_string())?;
    
    if pid_lock.is_some() {
        info!("Sidecar already running");
        return Ok(pid_lock.unwrap());
    }
    
    let child = Command::new("python3")
        .arg("-m")
        .arg("uvicorn")
        .arg("sidecar.server:app")
        .arg("--host")
        .arg("127.0.0.1")
        .arg("--port")
        .arg("8765")
        .current_dir(".")
        .spawn()
        .map_err(|e| format!("Failed to start sidecar: {}", e))?;
    
    let pid = child.id();
    *pid_lock = Some(pid);
    
    info!("Sidecar started with PID: {}", pid);
    
    Ok(pid)
}

#[tauri::command]
async fn stop_sidecar(app: tauri::AppHandle) -> Result<(), String> {
    use tauri::Manager;
    
    info!("Stopping Python sidecar");
    
    let state = app.state::<AppState>();
    let mut pid_lock = state.sidecar_pid.lock().map_err(|e| e.to_string())?;
    
    if let Some(pid) = pid_lock.take() {
        info!("Killing sidecar process with PID: {}", pid);
        #[cfg(windows)]
        {
            let _ = Command::new("taskkill").args(["/PID", &pid.to_string()]).spawn();
        }
        #[cfg(not(windows))]
        {
            let _ = Command::new("kill").arg(pid.to_string()).spawn();
        }
    }
    
    Ok(())
}
