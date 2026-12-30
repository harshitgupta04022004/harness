# """
# File System tools: read,write,list delete -a;; bounded to the workspace.
# """
 
# from pathlib import Path
# from tarfile import tar_filter
# import tomllib
# # from harness.tools.registry import tool
# from registry import tool
# # The workspace dorectory. All filesystem tools operate inside this 
# # we resolve it once at import to a canonical absolute path 
# WORKSPACE = Path("./workspace").resolve()

# WORKSPACE.mkdir(exist_ok=True)

# def _resolve_path(path : str)->Path:
#     """
#         Resolve `path` against the workspace and confirm it stays inside.
        
#         Raise ValueError if the resolved path escapes WORKSPACE - this is the hard 
#         constraint that prevents the agent from reading or modifying anything outside its sandbox
#     """

#     # Step 1: join the user-supplied path against the workspace then canonocalize.
#     # canonicalization expands `..` segments -without it '../../../etc/passwd`
#     # would slip past the check below 
#     target = (WORKSPACE/path).resolve()
    
#     # step 2: confirm the cannonical path is still inside the WORKSPACE,
#     # if   `..` walked the path out of the workspace, this catches it. 
#     if not target.is_relative_to(WORKSPACE):
#         raise ValueError(f"path escapes workspace : {path}")
#     return target



# @tool
# def read(path:str)->str:
#     """Read the contents of the file from the workspace, by path"""
#     return _resolve_path(path).read_text()
    

# @tool
# def write(path:str, content:str)->str:
#     """Write the content to a file in the workspace, creating it if needed
#     overwrites the file if it already exists. Returns confirmation with byte counts."""

#     # Step 1 resolve the target path safely
#     target = _resolve_path(path)

#     # Step 2
#     # Ensure parent directories exist so nested path like 
#     # `notes/research/findings.md` work without a prior mkdir call
#     target.parent.mkdir(parents=True,exist_ok=True)

#     # Step 3 
#     # write the content (overwrites if the file exits).
#     target.write_text(content)

#     # Step 4 : return a strctured confermation to the model can verify against.
#     return f"wrote {len(content)} bytes to {path}"


# @tool
# def ls(path:str=".")->str:
#     """
#     List the files and directories at the given path inside the workspace.
#     Defaults to the workspace root. Returns ine entry per lines
#     """
#     # Step 1: resolve the path safely. Default to workspace root.
#     target = _resolve_path(path)

#     # Step 2: Refuse if the target isn't a directory - return an error string
#     if not target.is_dir():
#         return f"error: not a Directory: {path}"

#     # Step 3 : sort entries for deterministic output; append `/` to directories 
#     # so the model can distinguish them from files at a glance.

#     entries = sorted(target.iterdir())

#     return "\n".join(e.name + ("/" if e.is_dir() else "") for e in entries)


# @tool
# def mkdir(path:str)->str:
#     """
#     Create a directory in the workspace, including any parent directorie.
#     No error if the directory already exists
#     """
#     # Step 1: resolve the target path safrly
#     target = _resolve_path(path)
    
#     # Step 2 : create the directory tree. `parents=True` builds the full chain 
#     # so the agent can create nested paths in one call. `exist_ok=True` makes
#     # re-creating an existing directory a no-op rather then an error

#     target.mkdir(parents=True,exist_ok=True)
#     return f"created directory {path}"


    
# @tool
# def delete(path:str)->str:
#     """Delete a file from the workspace. will not delete directories."""
#     # Step 1: resolve the path safely
#     target = _resolve_path(path)

#     # Step 2: refuse directories -reccursive delete is too high blast-radious
#     # for Chapter # (workspace is on the host). The constraint loosend in Chapter 5

#     if target.is_dir():
#         return f"error : refusing to delete directory: {path}"
    
#     # Setep 3. delete the file and confirm 
#     target.unlink()
#     return f"deleted {path}"




"""
Filesystem tools for the AI agent harness.

Available tools:
    read    - Read a text file.
    write   - Create or overwrite a text file.
    ls      - List directory contents.
    mkdir   - Create directories.
    delete  - Delete a file.

All operations are restricted to the workspace.

Every tool returns a JSON-formatted string so the result
can be directly inserted into a Chat Completions tool message.
"""

import json
from pathlib import Path

from .registry import tool


# ============================================================
# 1. WORKSPACE CONFIGURATION
# ============================================================

# Resolve the workspace relative to this module rather than
# the terminal's current working directory.
#
# harness/
# ├── agent.py
# ├── tools/
# │   └── filesystem.py
# └── workspace/

WORKSPACE = (
    Path(__file__).resolve().parent.parent / "workspace"
).resolve()

WORKSPACE.mkdir(parents=True, exist_ok=True)


# Maximum readable file size: 64 KB.
# Prevents large files from consuming excessive context.

MAX_READ_BYTES = 64 * 1024

# Maximum directory entries returned in one response.

MAX_LIST_ENTRIES = 200


# ============================================================
# 2. COMMON RESPONSE HELPERS
# ============================================================

def _success(
    operation: str,
    path: str,
    **data
) -> str:
    """
    Construct a successful JSON tool response.
    """

    return json.dumps(
        {
            "success": True,
            "operation": operation,
            "path": path,
            **data
        },
        ensure_ascii=False
    )


def _error(
    operation: str,
    path: str,
    code: str,
    message: str,
    suggestion: str = ""
) -> str:
    """
    Construct a structured JSON error response.

    Error codes allow the agent to distinguish different
    failure conditions and choose an appropriate action.
    """

    response = {
        "success": False,
        "operation": operation,
        "path": path,
        "error": {
            "code": code,
            "message": message
        }
    }

    if suggestion:
        response["suggestion"] = suggestion

    return json.dumps(
        response,
        ensure_ascii=False
    )


# ============================================================
# 3. WORKSPACE PATH RESOLUTION
# ============================================================

def _resolve_path(path: str) -> Path:
    """
    Resolve a workspace-relative path.

    Reject:
        - Empty paths
        - Absolute paths
        - Paths escaping the workspace
        - Symbolic links in the requested path

    Returns:
        Validated absolute Path object.

    Raises:
        ValueError if the supplied path is invalid.
    """

    # Step 1: Validate input.

    if not isinstance(path, str) or not path.strip():
        raise ValueError("Path must be a non-empty string.")

    supplied_path = Path(path)

    # Step 2: Reject absolute paths.

    if supplied_path.is_absolute():
        raise ValueError(
            "Absolute paths are not allowed."
        )

    # Step 3: Reject parent traversal.

    if ".." in supplied_path.parts:
        raise ValueError(
            "Parent directory traversal is not allowed."
        )

    # Step 4: Reject symbolic links, including linked parents.

    current = WORKSPACE

    for part in supplied_path.parts:

        current = current / part

        if current.is_symlink():
            raise ValueError(
                "Symbolic links are not allowed."
            )

    # Step 5: Canonicalize the path.

    target = (WORKSPACE / supplied_path).resolve()

    # Step 6: Verify workspace containment.

    if not target.is_relative_to(WORKSPACE):
        raise ValueError(
            "Path escapes the workspace."
        )

    return target


# ============================================================
# 4. READ TOOL
# ============================================================

@tool
def read(path: str) -> str:
    """
    Read a UTF-8 text file inside the workspace.

    Use this tool to inspect existing source code, Markdown,
    configuration files or other text files.

    Provide a workspace-relative file path.

    Returns the file content, byte count and line count.
    """

    operation = "read"

    try:

        # Step 1: Resolve the requested path.

        target = _resolve_path(path)

        # Step 2: Check whether the file exists.

        if not target.exists():

            return _error(
                operation,
                path,
                "FILE_NOT_FOUND",
                "The requested file does not exist.",
                "Check the path or create the file using write."
            )

        # Step 3: Reject directories and special files.

        if not target.is_file():

            return _error(
                operation,
                path,
                "NOT_A_FILE",
                "The requested path is not a regular file.",
                "Use ls to inspect a directory."
            )

        # Step 4: Read at most the configured limit.

        with target.open("rb") as file:
            raw = file.read(MAX_READ_BYTES + 1)

        if len(raw) > MAX_READ_BYTES:

            return _error(
                operation,
                path,
                "FILE_TOO_LARGE",
                f"File exceeds the {MAX_READ_BYTES}-byte limit.",
                "Use a smaller file or a chunked reading tool."
            )

        # Step 5: Decode UTF-8 content.

        content = raw.decode("utf-8")

        # Step 6: Return structured result.

        return _success(
            operation,
            path,
            content=content,
            bytes=len(raw),
            lines=len(content.splitlines()),
            empty=len(raw) == 0
        )

    except UnicodeDecodeError:

        return _error(
            operation,
            path,
            "INVALID_ENCODING",
            "The file is not valid UTF-8 text."
        )

    except ValueError as e:

        return _error(
            operation,
            path,
            "INVALID_PATH",
            str(e)
        )

    except PermissionError:

        return _error(
            operation,
            path,
            "PERMISSION_DENIED",
            "Permission denied while reading the file."
        )

    except OSError as e:

        return _error(
            operation,
            path,
            "READ_FAILED",
            e.strerror or "Unable to read the file."
        )


# ============================================================
# 5. WRITE TOOL
# ============================================================

@tool
def write(path: str, content: str) -> str:
    """
    Create or overwrite a UTF-8 text file inside the workspace.

    Automatically creates all missing parent directories.
    A separate mkdir or ls call is unnecessary before writing.

    Provide the complete file content.

    Existing file contents will be replaced.

    Returns the operation performed and number of bytes written.
    """

    operation = "write"

    try:

        # Step 1: Resolve the target path.

        target = _resolve_path(path)

        # Step 2: Validate content.

        if not isinstance(content, str):

            return _error(
                operation,
                path,
                "INVALID_CONTENT",
                "File content must be a string."
            )

        # Step 3: Prevent writing to directories or special files.

        if target.exists() and not target.is_file():

            return _error(
                operation,
                path,
                "NOT_A_FILE",
                "The target is not a regular file.",
                "Provide a filename including its extension."
            )

        # Step 4: Determine whether the file already exists.

        existed = target.exists()

        # Step 5: Create missing parent directories.

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Step 6: Encode and write the file.

        encoded_content = content.encode("utf-8")

        bytes_written = target.write_bytes(
            encoded_content
        )

        # Step 7: Return execution confirmation.

        return _success(
            operation,
            path,
            action="overwritten" if existed else "created",
            bytes_written=bytes_written,
            characters=len(content),
            lines=len(content.splitlines()),
            message="File written successfully."
        )

    except UnicodeEncodeError:

        return _error(
            operation,
            path,
            "INVALID_ENCODING",
            "Content cannot be encoded as UTF-8."
        )

    except ValueError as e:

        return _error(
            operation,
            path,
            "INVALID_PATH",
            str(e)
        )

    except PermissionError:

        return _error(
            operation,
            path,
            "PERMISSION_DENIED",
            "Permission denied while writing the file."
        )

    except (NotADirectoryError, FileExistsError):

        return _error(
            operation,
            path,
            "INVALID_PARENT",
            "A parent path is an existing file.",
            "Provide a valid directory path."
        )

    except OSError as e:

        return _error(
            operation,
            path,
            "WRITE_FAILED",
            e.strerror or "Unable to write the file."
        )


# ============================================================
# 6. LIST DIRECTORY TOOL
# ============================================================

@tool
def ls(path: str = ".") -> str:
    """
    List files and directories inside the workspace.

    Defaults to the workspace root.

    Returns a sorted list of entries and their types.

    An empty directory is a successful result.
    Do not repeat this tool with identical arguments unless
    the workspace contents have changed.
    """

    operation = "ls"

    try:

        # Step 1: Resolve the directory.

        target = _resolve_path(path)

        # Step 2: Check directory existence.

        if not target.exists():

            return _error(
                operation,
                path,
                "DIRECTORY_NOT_FOUND",
                "The requested directory does not exist.",
                (
                    "Use mkdir to create the directory or "
                    "write directly to a file inside it."
                )
            )

        # Step 3: Verify the path is a directory.

        if not target.is_dir():

            return _error(
                operation,
                path,
                "NOT_A_DIRECTORY",
                "The requested path is not a directory.",
                "Use read if you want to inspect a file."
            )

        # Step 4: Sort entries deterministically.

        items = sorted(
            target.iterdir(),
            key=lambda item: (item.name.lower(), item.name)
        )

        total_entries = len(items)

        entries = []

        # Step 5: Construct structured directory entries.

        for item in items[:MAX_LIST_ENTRIES]:

            if item.is_symlink():
                item_type = "symlink"

            elif item.is_dir():
                item_type = "directory"

            elif item.is_file():
                item_type = "file"

            else:
                item_type = "other"

            entries.append({
                "name": item.name,
                "type": item_type
            })

        # Step 6: Return explicit empty-directory information.

        return _success(
            operation,
            path,
            empty=total_entries == 0,
            total_entries=total_entries,
            returned_entries=len(entries),
            truncated=total_entries > MAX_LIST_ENTRIES,
            entries=entries,
            message=(
                "Directory is empty."
                if total_entries == 0
                else "Directory listed successfully."
            )
        )

    except ValueError as e:

        return _error(
            operation,
            path,
            "INVALID_PATH",
            str(e)
        )

    except PermissionError:

        return _error(
            operation,
            path,
            "PERMISSION_DENIED",
            "Permission denied while listing the directory."
        )

    except OSError as e:

        return _error(
            operation,
            path,
            "LIST_FAILED",
            e.strerror or "Unable to list the directory."
        )


# ============================================================
# 7. CREATE DIRECTORY TOOL
# ============================================================

@tool
def mkdir(path: str) -> str:
    """
    Create a directory inside the workspace.

    Automatically creates missing parent directories.

    If the directory already exists, the operation succeeds
    without modifying the existing directory.

    This tool is unnecessary before write because write
    creates missing parent directories automatically.
    """

    operation = "mkdir"

    try:

        # Step 1: Resolve the directory path.

        target = _resolve_path(path)

        # Step 2: Handle an existing path.

        if target.exists():

            if target.is_dir():

                return _success(
                    operation,
                    path,
                    created=False,
                    already_exists=True,
                    message="Directory already exists."
                )

            return _error(
                operation,
                path,
                "PATH_ALREADY_EXISTS",
                "A non-directory entry already exists at this path.",
                "Choose a different directory name."
            )

        # Step 3: Create the directory and its parents.

        target.mkdir(
            parents=True,
            exist_ok=True
        )

        # Step 4: Confirm successful creation.

        return _success(
            operation,
            path,
            created=True,
            already_exists=False,
            message="Directory created successfully."
        )

    except ValueError as e:

        return _error(
            operation,
            path,
            "INVALID_PATH",
            str(e)
        )

    except PermissionError:

        return _error(
            operation,
            path,
            "PERMISSION_DENIED",
            "Permission denied while creating the directory."
        )

    except (NotADirectoryError, FileExistsError):

        return _error(
            operation,
            path,
            "INVALID_PARENT",
            "A parent path is not a directory."
        )

    except OSError as e:

        return _error(
            operation,
            path,
            "MKDIR_FAILED",
            e.strerror or "Unable to create the directory."
        )


# ============================================================
# 8. DELETE TOOL
# ============================================================

@tool
def delete(path: str) -> str:
    """
    Permanently delete a single regular file from the workspace.

    Only use this tool when file deletion is explicitly requested.

    Directories and symbolic links cannot be deleted.

    Returns confirmation after successful deletion.
    """

    operation = "delete"

    try:

        # Step 1: Resolve the target path.

        target = _resolve_path(path)

        # Step 2: Prevent workspace root deletion.

        if target == WORKSPACE:

            return _error(
                operation,
                path,
                "WORKSPACE_PROTECTED",
                "The workspace root cannot be deleted."
            )

        # Step 3: Check file existence.

        if not target.exists():

            return _error(
                operation,
                path,
                "FILE_NOT_FOUND",
                "The requested file does not exist."
            )

        # Step 4: Prevent directory deletion.

        if target.is_dir():

            return _error(
                operation,
                path,
                "DIRECTORY_DELETE_FORBIDDEN",
                "Deleting directories is not permitted."
            )

        # Step 5: Permit regular files only.

        if not target.is_file():

            return _error(
                operation,
                path,
                "NOT_A_FILE",
                "Only regular files can be deleted."
            )

        # Step 6: Capture the file size before deletion.

        file_size = target.stat().st_size

        # Step 7: Delete the file.

        target.unlink()

        # Step 8: Confirm deletion.

        return _success(
            operation,
            path,
            deleted=True,
            bytes_deleted=file_size,
            message="File deleted successfully."
        )

    except ValueError as e:

        return _error(
            operation,
            path,
            "INVALID_PATH",
            str(e)
        )

    except PermissionError:

        return _error(
            operation,
            path,
            "PERMISSION_DENIED",
            "Permission denied while deleting the file."
        )

    except OSError as e:

        return _error(
            operation,
            path,
            "DELETE_FAILED",
            e.strerror or "Unable to delete the file."
        )