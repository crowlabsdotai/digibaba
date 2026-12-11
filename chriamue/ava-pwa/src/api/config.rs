use super::ApiError;
use gloo::storage::{LocalStorage, Storage};
use serde::{Deserialize, Serialize};

const STORAGE_KEY: &str = "ava.server";

#[derive(Clone, Debug, Deserialize, Serialize, PartialEq)]
pub struct ServerConfig {
    pub server: String,
    pub port: String,
    pub base_url: String,
}

impl ServerConfig {
    pub fn new(server: &str, port: &str) -> Result<Self, ApiError> {
        let address = server.trim();
        if address.is_empty() {
            return Err(ApiError::Message("Enter a server address.".into()));
        }
        let port_number: u16 = port
            .parse()
            .ok()
            .filter(|n| *n > 0)
            .ok_or_else(|| ApiError::Message("Port must be between 1 and 65535.".into()))?;
        let address = if address.contains("://") {
            address.to_owned()
        } else {
            format!("http://{address}")
        };
        let mut url = url::Url::parse(&address)
            .map_err(|_| ApiError::Message("Enter a valid server address.".into()))?;
        if !matches!(url.scheme(), "http" | "https")
            || !url.has_host()
            || !url.username().is_empty()
            || url.password().is_some()
            || url.path() != "/"
            || url.query().is_some()
            || url.fragment().is_some()
        {
            return Err(ApiError::Message(
                "Use an HTTP or HTTPS server address without a path or credentials.".into(),
            ));
        }
        url.set_port(None)
            .map_err(|_| ApiError::Message("Invalid server address.".into()))?;
        let server = url.origin().ascii_serialization();
        url.set_port(Some(port_number))
            .map_err(|_| ApiError::Message("Invalid server port.".into()))?;
        Ok(Self {
            server,
            port: port_number.to_string(),
            base_url: url.origin().ascii_serialization(),
        })
    }
}

pub fn load_config() -> ServerConfig {
    if let Ok(saved) = LocalStorage::get::<ServerConfig>(STORAGE_KEY)
        && let Ok(config) = ServerConfig::new(&saved.server, &saved.port)
    {
        return config;
    }
    let host = web_sys::window()
        .and_then(|w| w.location().hostname().ok())
        .filter(|host| !host.is_empty())
        .unwrap_or_else(|| "localhost".into());
    ServerConfig::new(&host, "8787").unwrap_or_else(|_| ServerConfig {
        server: "http://localhost".into(),
        port: "8787".into(),
        base_url: "http://localhost:8787".into(),
    })
}

pub fn save_configuration(server: &str, port: &str) -> Result<ServerConfig, ApiError> {
    let config = ServerConfig::new(server, port)?;
    LocalStorage::set(STORAGE_KEY, &config)
        .map_err(|e| ApiError::Message(format!("Could not save server settings: {e}")))?;
    Ok(config)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn normalizes_server_and_separate_port() -> Result<(), ApiError> {
        let config = ServerConfig::new(" https://192.168.1.20:9000 ", "8787")?;
        assert_eq!(config.server, "https://192.168.1.20");
        assert_eq!(config.base_url, "https://192.168.1.20:8787");
        assert_eq!(
            ServerConfig::new("localhost", "8787")?.base_url,
            "http://localhost:8787"
        );
        assert_eq!(
            ServerConfig::new("[::1]", "8787")?.base_url,
            "http://[::1]:8787"
        );
        Ok(())
    }
    #[test]
    fn rejects_invalid_endpoints() {
        for port in ["0", "65536", "abc", "80.5", ""] {
            assert!(ServerConfig::new("localhost", port).is_err());
        }
        for host in [
            "",
            "ftp://example.com",
            "http://user:pass@example.com",
            "http://localhost/path",
            "http://localhost?x=1",
        ] {
            assert!(ServerConfig::new(host, "8787").is_err());
        }
    }
}
