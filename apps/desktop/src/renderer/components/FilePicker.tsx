interface FilePickerProps {
  selectedPath: string | null;
  onSelect: () => void;
}

export function FilePicker({ selectedPath, onSelect }: FilePickerProps) {
  return (
    <div className="file-picker">
      <button className="primary" onClick={onSelect}>
        Select audio or video
      </button>
      <div className="selected-path">{selectedPath ?? "No file selected"}</div>
    </div>
  );
}

