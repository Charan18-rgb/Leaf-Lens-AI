export function AboutPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-stone-900">About LeafLens AI &amp; Limitations</h1>
        <p className="mt-1 text-sm text-stone-600">
          Built for HACKKSHETRA 3.0 (VVCE, Mysuru) — Software-only preliminary agricultural screening.
        </p>
      </div>

      <div className="rounded-xl border border-stone-200 bg-white p-6 space-y-3 text-sm text-stone-700">
        <h2 className="text-base font-semibold text-stone-900">Supported Scope</h2>
        <p>
          LeafLens AI evaluates 15 classes across <strong>Tomato (10), Potato (3), and Bell Pepper (2)</strong>. It does not support Indian chilli varieties or crops outside this scope.
        </p>

        <h2 className="pt-2 text-base font-semibold text-stone-900">Key Technical Limitations</h2>
        <ul className="list-disc space-y-1 pl-5">
          <li>Brightness and blur checks validate photo clarity only—they do not verify leaf presence.</li>
          <li>Softmax confidence cannot reliably detect out-of-distribution or non-leaf photographs.</li>
          <li>Models trained on laboratory-style datasets (PlantVillage) experience domain shift on real farm backgrounds.</li>
          <li>LeafLens AI does not replace certified agronomists or laboratory testing and never prescribes chemical dosages.</li>
        </ul>

        <h2 className="pt-2 text-base font-semibold text-stone-900">Dataset &amp; Source Attributions</h2>
        <ul className="list-disc space-y-1 pl-5">
          <li>
            <strong>PlantVillage:</strong> Mohanty et al. (2016), CC BY-SA 3.0 (<code>mohanty/PlantVillage</code>).
          </li>
          <li>
            <strong>PlantDoc:</strong> Singh et al. (2020), CC BY 4.0 (<code>pratikkayal/PlantDoc-Dataset</code>, exploratory field evaluation).
          </li>
          <li>
            <strong>Agricultural Guidance:</strong> TNAU Agritech Portal, ICAR-IIHR, ICAR-CPRI, and ICAR KVK Portal.
          </li>
        </ul>
      </div>
    </div>
  );
}
