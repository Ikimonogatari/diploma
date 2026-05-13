import { notFound } from "next/navigation";
import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { PredictionChart } from "@/components/diagnose/PredictionChart";
import { GradCAMViewer } from "@/components/diagnose/GradCAMViewer";
import { LABEL_NAMES } from "@/lib/constants";
import { ArrowLeft, User, Clock, FileText } from "lucide-react";

export default async function DiagnosisResultPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const supabase = await createClient();
  const { data: d } = await supabase
    .from("diagnoses")
    .select("*, patients(full_name, patient_code)")
    .eq("id", id)
    .single();
  if (!d) notFound();

  let imageUrl = "";
  let gradcamUrl = "";
  if (d.image_path) {
    imageUrl = supabase.storage
      .from("images")
      .getPublicUrl(d.image_path).data.publicUrl;
  }
  if (d.gradcam_path) {
    gradcamUrl = supabase.storage
      .from("images")
      .getPublicUrl(d.gradcam_path).data.publicUrl;
  }

  const patient = d.patients as unknown as {
    full_name: string;
    patient_code: string;
  } | null;

  return (
    <div className="space-y-6">
      {/* Back + header */}
      <div>
        <Link
          href={`/patients`}
          className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-slate-600 transition-colors mb-4"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          Өвчтөнүүд
        </Link>
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Оношилгооны үр дүн</h1>
            <div className="flex items-center gap-4 mt-2">
              <div className="flex items-center gap-1.5 text-sm text-slate-500">
                <User className="w-3.5 h-3.5" />
                {patient?.full_name ?? "—"} · {patient?.patient_code ?? ""}
              </div>
              <div className="flex items-center gap-1.5 text-sm text-slate-400">
                <Clock className="w-3.5 h-3.5" />
                {new Date(d.created_at).toLocaleString("mn-MN")}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Image viewer */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-100">
            <h2 className="text-sm font-semibold text-slate-900">Зураг / Grad-CAM</h2>
          </div>
          <div className="p-5">
            <GradCAMViewer imageUrl={imageUrl} gradcamUrl={gradcamUrl} />
          </div>
        </div>

        {/* Results column */}
        <div className="space-y-4">
          {/* Detected diseases */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-4">Илэрсэн өвчнүүд</h2>
            {Array.isArray(d.top_labels) && d.top_labels.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {d.top_labels.map((label: string) => (
                  <span
                    key={label}
                    className="inline-flex px-3 py-1 text-sm font-medium bg-sky-600 text-white rounded-full"
                  >
                    {LABEL_NAMES[label] ?? label}
                  </span>
                ))}
              </div>
            ) : (
              <div className="flex items-center gap-2 p-3 bg-green-50 border border-green-100 rounded-lg">
                <span className="w-2 h-2 rounded-full bg-green-500" />
                <p className="text-sm text-green-700 font-medium">Өвчин илрээгүй</p>
              </div>
            )}
          </div>

          {/* Probability chart */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
            <h2 className="text-sm font-semibold text-slate-900 mb-4">
              Өвчний магадлал
              <span className="ml-1.5 text-xs font-normal text-slate-400">(дээд 10)</span>
            </h2>
            {d.predictions ? (
              <PredictionChart
                predictions={d.predictions as Record<string, number>}
                topLabels={(d.top_labels ?? []) as string[]}
              />
            ) : (
              <p className="text-sm text-slate-400">Өгөгдөл байхгүй</p>
            )}
          </div>

          {/* Notes */}
          {d.notes && (
            <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
              <div className="flex items-center gap-2 mb-3">
                <FileText className="w-4 h-4 text-slate-400" />
                <h2 className="text-sm font-semibold text-slate-900">Эмчийн тэмдэглэл</h2>
              </div>
              <p className="text-sm text-slate-600 leading-relaxed">{d.notes}</p>
            </div>
          )}
        </div>
      </div>

      {/* Disclaimer */}
      <p className="text-xs text-slate-400 text-center">
        Энэхүү оношилгоо нь туслах шинжилгээ бөгөөд мэргэжлийн эмчийн үзлэгийг орлохгүй.
      </p>
    </div>
  );
}
