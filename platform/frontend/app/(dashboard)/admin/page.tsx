import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";

const roleLabel: Record<string, string> = {
  admin: "Админ",
  doctor: "Эмч",
  patient: "Өвчтөн",
};

export default async function AdminPage() {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) redirect("/login");

  const { data: profile } = await supabase
    .from("profiles")
    .select("role")
    .eq("id", user.id)
    .single();
  if (profile?.role !== "admin") redirect("/dashboard");

  const { data: users } = await supabase
    .from("profiles")
    .select("id, full_name, role, created_at")
    .order("created_at", { ascending: false });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900">
        Хэрэглэгчийн удирдлага
      </h1>
      <div className="bg-white rounded-xl border border-slate-200">
        <div className="px-5 py-4 border-b border-slate-100">
          <h2 className="text-base font-medium text-slate-900">Бүх хэрэглэгч</h2>
        </div>
        <div className="divide-y divide-slate-100">
          {users?.map((u) => (
            <div key={u.id} className="flex items-center justify-between px-5 py-4">
              <div>
                <p className="text-sm font-medium text-slate-900">
                  {u.full_name ?? "—"}
                </p>
                <p className="text-xs text-slate-400 mt-0.5">
                  {new Date(u.created_at).toLocaleDateString("mn-MN")}
                </p>
              </div>
              <span className="inline-flex px-2 py-0.5 text-xs border border-slate-200 text-slate-600 rounded-full">
                {roleLabel[u.role] ?? u.role}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
