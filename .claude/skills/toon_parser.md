# TOON Parser/Writer Skill

## Purpose
This skill provides functionalities to parse, write, and update fields within TOON (Typed Object Notation) formatted files. TOON is used for all inter-agent communication and data storage in this MCP system.

## Functions

### `parse_toon(file_path: string)`
- **Description**: Reads a TOON file and parses its content into a structured object.
- **Parameters**:
  - `file_path`: (string) The absolute path to the TOON file to parse.
- **Returns**: A structured representation of the TOON content (e.g., a dictionary or object that can be easily queried).

### `write_toon(file_path: string, content: object)`
- **Description**: Writes a structured object to a TOON file.
- **Parameters**:
  - `file_path`: (string) The absolute path where the TOON file should be written.
  - `content`: (object) The structured data to be written, which will be serialized into TOON format.
- **Returns**: Confirmation of successful write operation.

### `update_field(file_path: string, field_path: string, new_value: any)`
- **Description**: Updates a specific field within an existing TOON file. The `field_path` can specify nested fields using dot notation (e.g., `problem_groups[0].priority`).
- **Parameters**:
  - `file_path`: (string) The absolute path to the TOON file to modify.
  - `field_path`: (string) The dot-separated path to the field to update. Array indices can be specified (e.g., `problems_found[0].severity`).
  - `new_value`: (any) The new value to set for the specified field.
- **Returns**: Confirmation of successful update operation.

## Backend Integration

This skill would interface with a dedicated Python module or utility responsible for serializing and deserializing TOON data. While `functions.py` and `aggregators.py` focus on network analysis and data management, a separate TOON utility (not explicitly shown in the provided Python files) would handle the low-level parsing and writing operations.

-   **`parse_toon`**: This function would call a backend utility to read the specified TOON file, validate its structure, and convert it into a Python-native data structure (e.g., a dictionary or custom object).
-   **`write_toon`**: This function would take a Python data structure, serialize it into the TOON format using the backend utility, and write it to the specified file path.
-   **`update_field`**: This function would involve reading the TOON file (using the parse utility), modifying the specified field in the Python data structure, and then writing the updated structure back to the TOON file (using the write utility).

## Usage Examples

**Parse a diagnostic report:**
```claude
call TOON_Parser_Writer.parse_toon(file_path: "clusters/PBL1/diagnostic_report.toon")
```

**Write a new solution proposal:**
```claude
call TOON_Parser_Writer.write_toon(file_path: "clusters/PBL1/solution_proposal.toon", content: {target_group: "PBL1", modifications: [...]})
```

**Update the status in mcp_context.toon:**
```claude
call TOON_Parser_Writer.update_field(file_path: "mcp_context.toon", field_path: "status", new_value: "diagnosed")
```