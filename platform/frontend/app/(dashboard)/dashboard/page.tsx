import { createClient } from "@/lib/supabase/server";
import { Users, Stethoscope, Activity, ArrowRight } from "lucide-react";
import Link from "next/link";
import { LABEL_NAMES } from "@/lib/constants";

export default async function DashboardPage() {
  const supabase = await createClient();
  const { count: patientCount } = await supabase
    .from("patients")
    .select("*", { count: "exact", head: true });
  const { count: diagnosisCount } = await supabase
    .from("diagnoses")
    .select("*", { count: "exact", head: true });
  const { data: recentDiagnoses } = await supabase
    .from("diagnoses")
    .select("id, created_at, top_labels, patients(full_name)")
    .order("created_at", { ascending: false })
    .limit(5);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Хяналтын самбар</h1>
        <p className="text-sm text-slate-500 mt-1">Торлог бүрхэвчийн оношилгооны систем</p>
      </div>

      {/* Stat cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="flex items-start justify-between mb-4">
            <div className="w-10 h-10 rounded-lg bg-sky-50 flex items-center justify-center">
              <Users className="w-5 h-5 text-sky-600" />
            </div>
          </div>
          <p className="text-3xl font-bold text-slate-900">{patientCount ?? 0}</p>
          <p className="text-sm text-slate-500 mt-1">Нийт өвчтөн</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="flex items-start justify-between mb-4">
            <div className="w-10 h-10 rounded-lg bg-teal-50 flex items-center justify-center">
              <Stethoscope className="w-5 h-5 text-teal-600" />
            </div>
          </div>
          <p className="text-3xl font-bold text-slate-900">{diagnosisCount ?? 0}</p>
          <p className="text-sm text-slate-500 mt-1">Нийт оношилгоо</p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <div className="flex items-start justify-between mb-4">
            <div className="w-10 h-10 rounded-lg bg-green-50 flex items-center justify-center">
              <Activity className="w-5 h-5 text-green-600" />
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
            <p className="text-lg font-semibold text-green-700">Ажиллаж байна</p>
          </div>
          <p className="text-sm text-slate-500 mt-1">Системийн төлөв</p>
        </div>
      </div>

      {/* Recent diagnoses */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm">
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100">
          <h2 className="text-sm font-semibold text-slate-900">Сүүлийн оношилгоонууд</h2>
          <Link href="/patients" className="flex items-center gap-1 text-xs text-sky-600 hover:text-sky-700 transition-colors">
            Бүгдийг харах <ArrowRight className="w-3 h-3" />
          </Link>
        </div>
        {recentDiagnoses && recentDiagnoses.length > 0 ? (
          <div className="divide-y divide-slate-50">
            {recentDiagnoses.map((d) => (
              <Link
                key={d.id}
                href={`/diagnose/${d.id}`}
                className="flex items-center justify-between px-5 py-3.5 hover:bg-slate-50 transition-colors group"
              >
                <div className="flex items-center gap-3 min-w-0">
                  <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center shrink-0">
                    <Users className="w-3.5 h-3.5 text-slate-400" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-slate-800 truncate">
                      {(d.patients as unknown as { full_name: string } | null)?.full_name ?? "—"}
                    </p>
                    <p className="text-xs text-slate-500 truncate">
                      {Array.isArray(d.top_labels) && d.top_labels.length > 0
                        ? d.top_labels.map((l: string) => LABEL_NAMES[l] ?? l).join(", ")
                        : "Шошго байхгүй"}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="text-xs text-slate-400">
                    {new Date(d.created_at).toLocaleDateString("mn-MN")}
                  </span>
                  <ArrowRight className="w-3.5 h-3.5 text-slate-300 group-hover:text-slate-500 transition-colors" />
                </div>
              </Link>
            ))}
          </div>
        ) : (
          <div className="px-5 py-10 text-center">
            <Stethoscope className="w-8 h-8 text-slate-200 mx-auto mb-2" />
            <p className="text-sm text-slate-400">Оношилгоо байхгүй байна</p>
          </div>
        )}
      </div>
    </div>
  );
}
