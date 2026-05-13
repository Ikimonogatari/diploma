import Link from "next/link";
import { createClient } from "@/lib/supabase/server";
import { Plus, User, ChevronRight, Search } from "lucide-react";

export default async function PatientsPage() {
  const supabase = await createClient();
  const { data: patients } = await supabase
    .from("patients")
    .select("id, patient_code, full_name, phone, created_at, gender")
    .order("created_at", { ascending: false });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Өвчтөнүүд</h1>
          <p className="text-sm text-slate-500 mt-1">
            Нийт {patients?.length ?? 0} өвчтөн бүртгэлтэй
          </p>
        </div>
        <Link
          href="/patients/new"
          className="flex items-center gap-2 px-4 py-2.5 text-sm font-semibold text-white bg-sky-600 rounded-lg hover:bg-sky-700 transition-colors shadow-sm"
        >
          <Plus className="w-4 h-4" />
          Шинэ өвчтөн
        </Link>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        {patients && patients.length > 0 ? (
          <>
            {/* Table header */}
            <div className="grid grid-cols-[auto_1fr_1fr_auto] gap-4 px-5 py-3 border-b border-slate-100 bg-slate-50">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide col-span-1 w-8" />
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Нэр / Код</span>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Утас</span>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Бүртгэсэн</span>
            </div>
            <div className="divide-y divide-slate-50">
              {patients.map((p) => (
                <Link
                  key={p.id}
                  href={`/patients/${p.id}`}
                  className="grid grid-cols-[auto_1fr_1fr_auto] gap-4 items-center px-5 py-4 hover:bg-slate-50 transition-colors group"
                >
                  <div className="w-8 h-8 rounded-full bg-sky-50 flex items-center justify-center shrink-0">
                    <User className="w-3.5 h-3.5 text-sky-500" />
                  </div>
                  <div className="min-w-0">
                    <p className="text-sm font-medium text-slate-900 truncate">{p.full_name}</p>
                    <p className="text-xs text-slate-400 mt-0.5">{p.patient_code}</p>
                  </div>
                  <p className="text-sm text-slate-600">{p.phone ?? "—"}</p>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-slate-400">
                      {new Date(p.created_at).toLocaleDateString("mn-MN")}
                    </span>
                    <ChevronRight className="w-4 h-4 text-slate-300 group-hover:text-slate-500 transition-colors" />
                  </div>
                </Link>
              ))}
            </div>
          </>
        ) : (
          <div className="py-16 text-center">
            <Search className="w-10 h-10 text-slate-200 mx-auto mb-3" />
            <p className="text-sm font-medium text-slate-500">Өвчтөн бүртгэгдээгүй байна</p>
            <p className="text-xs text-slate-400 mt-1">Шинэ өвчтөн нэмэхийн тулд дээрх товчийг дарна уу</p>
          </div>
        )}
      </div>
    </div>
  );
}
