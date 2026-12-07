//! Generic output helpers shared by the command handlers: atomic file writes,
//! resident-memory and timing metrics, and small formatting utilities.

use serde::Serialize;
use std::error::Error;
use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};
#[cfg(feature = "research")]
use std::time::Duration;

/// Own only a file that this operation created exclusively. Predictable legacy
/// `destination.tmp` names could truncate a symlink target or another writer.
struct TemporaryOutput {
    path: PathBuf,
    file: Option<fs::File>,
    committed: bool,
}

impl TemporaryOutput {
    fn new(destination: &Path) -> io::Result<Self> {
        static NEXT: AtomicU64 = AtomicU64::new(0);
        if destination.file_name().is_none() {
            return Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "output needs a file name",
            ));
        }
        for _ in 0..128 {
            // Same directory permits atomic rename, without extending an
            // already maximal-length destination file name.
            let path = destination.with_file_name(format!(
                ".stericx-{}-{}.tmp",
                std::process::id(),
                NEXT.fetch_add(1, Ordering::Relaxed)
            ));
            match fs::OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&path)
            {
                Ok(file) => {
                    return Ok(Self {
                        path,
                        file: Some(file),
                        committed: false,
                    });
                }
                Err(error) if error.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(error) => return Err(error),
            }
        }
        Err(io::Error::new(
            io::ErrorKind::AlreadyExists,
            "could not reserve a unique temporary output",
        ))
    }
}

impl Drop for TemporaryOutput {
    fn drop(&mut self) {
        // Close before removal, including on platforms that deny deletion of
        // open files. Never remove a name after it has been renamed successfully.
        drop(self.file.take());
        if !self.committed {
            let _ = fs::remove_file(&self.path);
        }
    }
}

fn atomic_write_with(
    path: &Path,
    write: impl FnOnce(&mut fs::File) -> Result<(), Box<dyn Error>>,
) -> Result<(), Box<dyn Error>> {
    ensure_parent(path)?;
    let mut temporary = TemporaryOutput::new(path)?;
    write(
        temporary
            .file
            .as_mut()
            .expect("new temporary owns its file"),
    )?;
    drop(temporary.file.take());
    fs::rename(&temporary.path, path)?;
    temporary.committed = true;
    Ok(())
}

pub(crate) fn ensure_parent(path: &Path) -> std::io::Result<()> {
    if let Some(parent) = path
        .parent()
        .filter(|parent| !parent.as_os_str().is_empty())
    {
        fs::create_dir_all(parent)?;
    }
    Ok(())
}

pub(crate) fn atomic_write_json<T: Serialize>(
    value: &T,
    path: &Path,
) -> Result<(), Box<dyn Error>> {
    let json = serde_json::to_string_pretty(value)?;
    write_atomic_text(path, &format!("{json}\n"))
}

pub(crate) fn write_atomic_text(path: &Path, contents: &str) -> Result<(), Box<dyn Error>> {
    atomic_write_with(path, |file| Ok(file.write_all(contents.as_bytes())?))
}

#[cfg(feature = "research")]
pub(crate) fn atomic_write_csv_rows<T: Serialize>(
    rows: &[T],
    path: &Path,
) -> Result<(), Box<dyn Error>> {
    atomic_write_with(path, |file| {
        let mut writer = csv::Writer::from_writer(file);
        for row in rows {
            writer.serialize(row)?;
        }
        writer.flush()?;
        Ok(())
    })
}

#[cfg(feature = "research")]
pub(crate) fn display_optional_metric(value: Option<f64>) -> String {
    value.map_or_else(|| "unavailable".into(), |value| format!("{value:.8}"))
}

#[cfg(feature = "research")]
pub(crate) fn fnv1a64(bytes: &[u8]) -> u64 {
    bytes.iter().fold(0xcbf2_9ce4_8422_2325, |hash, byte| {
        (hash ^ u64::from(*byte)).wrapping_mul(0x0000_0100_0000_01b3)
    })
}

pub(crate) fn resident_memory_bytes() -> Option<u64> {
    let status = fs::read_to_string("/proc/self/status").ok()?;
    let line = status.lines().find(|line| line.starts_with("VmRSS:"))?;
    let kibibytes = line.split_whitespace().nth(1)?.parse::<u64>().ok()?;
    kibibytes.checked_mul(1_024)
}

pub(crate) fn print_memory_metrics(start: Option<u64>, end: Option<u64>) {
    match start {
        Some(bytes) => println!("rss_start_bytes={bytes}"),
        None => println!("rss_start_bytes=unavailable"),
    }
    match end {
        Some(bytes) => println!("rss_end_bytes={bytes}"),
        None => println!("rss_end_bytes=unavailable"),
    }
    match (start, end) {
        (Some(start), Some(end)) => {
            println!("rss_delta_bytes={}", i128::from(end) - i128::from(start));
        }
        _ => println!("rss_delta_bytes=unavailable"),
    }
}

#[cfg(feature = "research")]
pub(crate) fn millis(duration: Duration) -> f64 {
    duration.as_secs_f64() * 1_000.0
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::test_support::temporary_directory;

    #[cfg(unix)]
    #[test]
    fn atomic_writes_do_not_follow_an_existing_temporary_symlink() {
        let directory = temporary_directory("atomic_symlink");
        fs::create_dir(&directory).unwrap();
        let victim = directory.join("unrelated.txt");
        fs::write(&victim, "untouched").unwrap();
        let destination = directory.join("output.json");
        std::os::unix::fs::symlink(&victim, directory.join("output.json.tmp")).unwrap();
        atomic_write_json(&serde_json::json!({"value": 1}), &destination).unwrap();
        assert_eq!(fs::read_to_string(&victim).unwrap(), "untouched");
        assert!(
            !fs::symlink_metadata(&destination)
                .unwrap()
                .file_type()
                .is_symlink()
        );
        assert_eq!(
            fs::read_to_string(&destination).unwrap(),
            "{\n  \"value\": 1\n}\n"
        );
        fs::remove_dir_all(directory).unwrap();
    }

    #[cfg(feature = "research")]
    #[test]
    fn failed_csv_serialization_keeps_destination_and_removes_own_temporary() {
        #[derive(Serialize)]
        struct InvalidRow {
            nested: Vec<u8>,
        }
        let directory = temporary_directory("atomic_csv_failure");
        fs::create_dir(&directory).unwrap();
        let destination = directory.join("output.csv");
        fs::write(&destination, "previous result").unwrap();
        assert!(atomic_write_csv_rows(&[InvalidRow { nested: vec![1, 2] }], &destination).is_err());
        assert_eq!(fs::read_to_string(&destination).unwrap(), "previous result");
        assert_eq!(fs::read_dir(&directory).unwrap().count(), 1);
        fs::remove_dir_all(directory).unwrap();
    }

    #[test]
    fn simultaneous_atomic_writers_each_publish_one_complete_output() {
        let directory = temporary_directory("atomic_parallel");
        fs::create_dir(&directory).unwrap();
        let destination = directory.join("output.txt");
        let barrier = std::sync::Arc::new(std::sync::Barrier::new(4));
        let jobs: Vec<_> = (0..4)
            .map(|i| {
                let path = destination.clone();
                let barrier = barrier.clone();
                std::thread::spawn(move || {
                    let text = format!("writer{i}\n").repeat(16_384);
                    barrier.wait();
                    write_atomic_text(&path, &text).map_err(|e| e.to_string())
                })
            })
            .collect();
        for job in jobs {
            job.join().unwrap().unwrap();
        }
        let result = fs::read_to_string(&destination).unwrap();
        assert!((0..4).any(|i| result == format!("writer{i}\n").repeat(16_384)));
        assert_eq!(fs::read_dir(&directory).unwrap().count(), 1);
        fs::remove_dir_all(directory).unwrap();
    }
}
