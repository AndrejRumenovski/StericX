//! Shared deterministic coordinate discovery for local database/search commands.
use std::collections::BTreeSet;
use std::io;
use std::path::{Path, PathBuf};

enum Pending {
    Visit(PathBuf),
    Leave(PathBuf),
}

/// Follow ordinary aliases, but reject a link back to an active ancestor.
/// The explicit stack avoids recursion on deeply nested input directories.
/// This is discovery, not a filesystem sandbox against concurrent mutation.
pub(super) fn collect(
    directory: &Path,
    allowed: &[String],
    found: &mut Vec<PathBuf>,
) -> io::Result<()> {
    let mut active = BTreeSet::new();
    let mut pending = vec![Pending::Visit(directory.to_owned())];
    while let Some(task) = pending.pop() {
        match task {
            Pending::Leave(identity) => {
                active.remove(&identity);
            }
            Pending::Visit(path) => {
                let metadata = std::fs::metadata(&path)?;
                if metadata.is_dir() {
                    let identity = std::fs::canonicalize(&path)?;
                    if !active.insert(identity.clone()) {
                        return Err(io::Error::new(
                            io::ErrorKind::InvalidData,
                            format!("directory cycle encountered at {}", path.display()),
                        ));
                    }
                    let mut children = std::fs::read_dir(&path)?
                        .map(|entry| entry.map(|e| e.path()))
                        .collect::<Result<Vec<_>, _>>()?;
                    children.sort();
                    pending.push(Pending::Leave(identity));
                    pending.extend(children.into_iter().rev().map(Pending::Visit));
                } else if path
                    .extension()
                    .and_then(|s| s.to_str())
                    .is_some_and(|extension| {
                        allowed
                            .iter()
                            .any(|allow| allow.eq_ignore_ascii_case(extension))
                    })
                {
                    if !metadata.is_file() {
                        return Err(io::Error::new(
                            io::ErrorKind::InvalidData,
                            format!("coordinate input is not a regular file: {}", path.display()),
                        ));
                    }
                    found.push(path);
                }
            }
        }
    }
    Ok(())
}

#[cfg(all(test, unix))]
mod tests {
    use super::*;

    #[test]
    fn noncyclic_aliases_remain_distinct_paths_in_lexical_order() {
        let root = crate::test_support::temporary_directory("coordinate_aliases");
        std::fs::create_dir_all(root.join("real/deep")).unwrap();
        std::fs::write(root.join("real/deep/a.XYZ"), "synthetic").unwrap();
        std::fs::write(root.join("real/ignored.txt"), "ignored").unwrap();
        std::os::unix::fs::symlink("real", root.join("alias")).unwrap();
        std::os::unix::fs::symlink("real/deep/a.XYZ", root.join("direct.xyz")).unwrap();
        let mut paths = Vec::new();
        collect(&root, &["xyz".into()], &mut paths).unwrap();
        assert_eq!(
            paths,
            ["alias/deep/a.XYZ", "direct.xyz", "real/deep/a.XYZ"].map(|p| root.join(p))
        );
        std::fs::remove_dir_all(root).unwrap();
    }

    #[test]
    fn special_coordinate_files_fail_instead_of_blocking_on_read() {
        let root = crate::test_support::temporary_directory("coordinate_special");
        std::fs::create_dir_all(&root).unwrap();
        // A device is nonregular without Unix sockets' short pathname limit,
        // which can be exceeded by macOS's normal temporary-directory prefix.
        std::os::unix::fs::symlink("/dev/null", root.join("special.xyz")).unwrap();
        let error = collect(&root, &["xyz".into()], &mut Vec::new()).unwrap_err();
        assert!(error.to_string().contains("not a regular file"));
        std::fs::remove_dir_all(root).unwrap();
    }
}
