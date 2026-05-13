"use client";
import { useState, useRef } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { Upload, ImageIcon, AlertCircle, Loader2 } from "lucide-react";

export default function DiagnosePage() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const patientId = searchParams.get("patientId") ?? "";
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [notes, setNotes] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  function handleFile(f: File) {
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    const f = e.dataTransfer.files[0];
    if (f && f.type.startsWith("image/")) handleFile(f);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) { setError("Зураг сонгоно уу"); return; }
    if (!patientId) { setError("Өвчтөний ID байхгүй байна"); return; }
    setLoading(true);
    setError(null);
    const fd = new FormData();
    fd.append("file", file);
    fd.append("patientId", patientId);
    if (notes) fd.append("notes", notes);
    const res = await fetch("/api/diagnose", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) {
      setError(data.error ?? "Алдаа гарлаа");
      setLoading(false);
      return;
    }
    router.push(`/diagnose/${data.diagnosisId}`);
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Оношилгоо хийх</h1>
        <p className="text-sm text-slate-500 mt-1">
          Fundus зургийг байршуулснаар AI загвар 20 өвчнийг таних болно
        </p>
      </div>

      {!patientId && (
        <div className="flex items-start gap-3 p-4 bg-amber-50 border border-amber-200 rounded-xl">
          <AlertCircle className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
          <p className="text-sm text-amber-700">
            Өвчтөний хуудаснаас &quot;Оношилгоо хийх&quot; товч дарж нэвтрэнэ үү
          </p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 items-start">
        {/* Upload form */}
        <div className="lg:col-span-3 bg-white rounded-xl border border-slate-200 shadow-sm p-6">
          <h2 className="text-sm font-semibold text-slate-900 mb-5">Fundus зураг оруулах</h2>
          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Drop zone */}
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              onDrop={handleDrop}
              onDragOver={(e) => e.preventDefault()}
              className="w-full border-2 border-dashed border-slate-200 hover:border-sky-400 rounded-xl transition-colors overflow-hidden"
            >
              {preview ? (
                <div className="relative">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={preview} alt="preview" className="w-full max-h-64 object-contain bg-slate-50 p-2" />
                  <div className="absolute inset-0 bg-black/0 hover:bg-black/10 transition-colors flex items-center justify-center">
                    <span className="opacity-0 hover:opacity-100 text-white text-xs bg-black/50 px-3 py-1 rounded-full transition-opacity">
                      Солих
                    </span>
                  </div>
                </div>
              ) : (
                <div className="p-10 flex flex-col items-center gap-3">
                  <div className="w-14 h-14 rounded-full bg-sky-50 flex items-center justify-center">
                    <ImageIcon className="w-7 h-7 text-sky-400" />
                  </div>
                  <div className="text-center">
                    <p className="text-sm font-medium text-slate-600">Зураг сонгохын тулд дарна уу</p>
                    <p className="text-xs text-slate-400 mt-1">эсвэл чирж тавина уу · PNG, JPG, TIFF</p>
                  </div>
                </div>
              )}
            </button>
            <input
              ref={inputRef}
              type="file"
              accept="image/*"
              className="hidden"
              onChange={(e) => {
                if (e.target.files?.[0]) handleFile(e.target.files[0]);
              }}
            />

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1.5">
                Эмчийн тэмдэглэл
                <span className="text-slate-400 font-normal ml-1">(заавал биш)</span>
              </label>
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={3}
                className="w-full px-3 py-2.5 text-sm border border-slate-200 rounded-lg bg-white outline-none focus:ring-2 focus:ring-sky-500/50 focus:border-sky-400 transition-all resize-none"
                placeholder="Эмчийн ажиглалт, шинж тэмдэг..."
              />
            </div>

            {error && (
              <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-lg">
                <AlertCircle className="w-4 h-4 text-red-500 shrink-0" />
                <p className="text-xs text-red-600">{error}</p>
              </div>
            )}

            <button
              type="submit"
              disabled={loading || !file || !patientId}
              className="w-full flex items-center justify-center gap-2 py-3 px-4 text-sm font-semibold text-white bg-sky-600 rounded-lg hover:bg-sky-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-sm"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  AI загвар шинжилж байна...
                </>
              ) : (
                <>
                  <Upload className="w-4 h-4" />
                  Оношилгоо хийх
                </>
              )}
            </button>
          </form>
        </div>

        {/* Info panel */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-sky-50 border border-sky-100 rounded-xl p-5">
            <h3 className="text-sm font-semibold text-sky-900 mb-3">Хэрхэн ажилладаг вэ?</h3>
            <ol className="space-y-2.5 text-xs text-sky-800">
              <li className="flex items-start gap-2">
                <span className="w-5 h-5 rounded-full bg-sky-200 text-sky-800 flex items-center justify-center font-semibold shrink-0 text-[10px]">1</span>
                Fundus зургийг байршуулна
              </li>
              <li className="flex items-start gap-2">
                <span className="w-5 h-5 rounded-full bg-sky-200 text-sky-800 flex items-center justify-center font-semibold shrink-0 text-[10px]">2</span>
                DenseNet-121 загвар 20 өвчнийг шинжилнэ
              </li>
              <li className="flex items-start gap-2">
                <span className="w-5 h-5 rounded-full bg-sky-200 text-sky-800 flex items-center justify-center font-semibold shrink-0 text-[10px]">3</span>
                Магадлал болон Grad-CAM дулааны зураглал гаргана
              </li>
            </ol>
          </div>
          <div className="bg-amber-50 border border-amber-100 rounded-xl p-4">
            <p className="text-xs text-amber-700">
              <span className="font-semibold">Анхааруулга:</span> Энэ систем нь туслах оношилгоо бөгөөд
              мэргэжлийн эмчийн үзлэгийг орлохгүй.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
