import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

const roleLabel: Record<string, string> = {
  admin: "Админ",
  doctor: "Эмч",
  patient: "Өвчтөн",
};

export default async function ProfilePage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: profile } = await supabase
    .from("profiles")
    .select("*")
    .eq("id", user.id)
    .single();

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900">Тохиргоо</h1>
      <div className="bg-white rounded-xl border border-slate-200 p-5 max-w-md">
        <h2 className="text-base font-medium text-slate-900 mb-4">Миний мэдээлэл</h2>
        <div className="space-y-3 text-sm">
          <div className="flex justify-between py-2 border-b border-slate-100">
            <span className="text-slate-500">И-мэйл</span>
            <span className="text-slate-900">{user.email}</span>
          </div>
          <div className="flex justify-between py-2 border-b border-slate-100">
            <span className="text-slate-500">Нэр</span>
            <span className="text-slate-900">{profile?.full_name ?? "—"}</span>
          </div>
          <div className="flex justify-between py-2 border-b border-slate-100">
            <span className="text-slate-500">Эрх</span>
            <span className="text-slate-900">
              {roleLabel[profile?.role ?? ""] ?? "—"}
            </span>
          </div>
          <div className="flex justify-between py-2">
            <span className="text-slate-500">Утас</span>
            <span className="text-slate-900">{profile?.phone ?? "—"}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
