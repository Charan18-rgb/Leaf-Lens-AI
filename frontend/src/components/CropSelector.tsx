interface CropSelectorProps {
  value: string;
  onChange: (val: string) => void;
  disabled?: boolean;
}

const CROPS = ["Not specified", "Tomato", "Potato", "Bell Pepper"];

export function CropSelector({ value, onChange, disabled }: CropSelectorProps) {
  return (
    <div className="rounded-xl border border-stone-200 bg-white p-4">
      <label htmlFor="crop-hint" className="block text-sm font-semibold text-stone-800">
        Optional Crop Selection
      </label>
      <p className="mt-0.5 text-xs text-stone-500">
        Supported crops: Tomato, Potato, and Bell Pepper (not Indian chilli varieties). Selecting a crop never overrides model evidence—it only flags mismatches for verification.
      </p>
      <select
        id="crop-hint"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        disabled={disabled}
        className="mt-2.5 w-full rounded-lg border border-stone-300 bg-white px-3 py-2 text-sm text-stone-800 focus:border-emerald-600 focus:outline-none"
      >
        {CROPS.map((crop) => (
          <option key={crop} value={crop}>
            {crop}
          </option>
        ))}
      </select>
    </div>
  );
}
