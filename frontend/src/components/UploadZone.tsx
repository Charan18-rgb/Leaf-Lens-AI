import React, { useRef, useState } from "react";
import { UploadCloud } from "lucide-react";

interface UploadZoneProps {
  onFileSelected: (file: File) => void;
  onValidationError: (msg: string) => void;
}

const MAX_BYTES = 10 * 1024 * 1024;
const ALLOWED_TYPES = new Set(["image/jpeg", "image/jpg", "image/png"]);

export function UploadZone({ onFileSelected, onValidationError }: UploadZoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  function handleFile(file: File | undefined) {
    if (!file) return;
    if (!ALLOWED_TYPES.has(file.type.toLowerCase())) {
      onValidationError("Unsupported file format. Please upload a JPG, JPEG, or PNG leaf image.");
      return;
    }
    if (file.size > MAX_BYTES) {
      onValidationError("File exceeds the 10 MB size limit. Please upload a smaller photograph.");
      return;
    }
    onValidationError("");
    onFileSelected(file);
  }

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setIsDragging(true);
      }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setIsDragging(false);
        handleFile(e.dataTransfer.files?.[0]);
      }}
      onClick={() => inputRef.current?.click()}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") inputRef.current?.click();
      }}
      className={`cursor-pointer rounded-xl border-2 border-dashed p-8 text-center transition-colors ${
        isDragging
          ? "border-emerald-600 bg-emerald-50"
          : "border-stone-300 bg-white hover:border-emerald-500 hover:bg-stone-50"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".jpg,.jpeg,.png,image/jpeg,image/png"
        className="hidden"
        onChange={(e) => handleFile(e.target.files?.[0])}
      />
      <UploadCloud className="mx-auto mb-3 h-10 w-10 text-emerald-700" />
      <p className="text-base font-semibold text-stone-800">
        Drag &amp; drop a plant leaf photograph, or click to browse
      </p>
      <p className="mt-1 text-sm text-stone-500">
        Supports JPG, JPEG, and PNG up to 10 MB. Best results in bright, natural daylight on a single leaf.
      </p>
    </div>
  );
}
