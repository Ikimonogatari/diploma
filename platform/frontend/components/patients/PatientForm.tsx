"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { createClient } from "@/lib/supabase/client";

export function PatientForm() {
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [dob, setDob] = useState("");
  const [gender, setGender] = useState("");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!fullName.trim()) {
      setError("Нэр оруулна уу");
      return;
    }
    setLoading(true);
    setError(null);
    const supabase = createClient();
    const {
      data: { user },
    } = await supabase.auth.getUser();
    if (!user) return;

    const { count } = await supabase
      .from("patients")
      .select("*", { count: "exact", head: true });
    const code = `PT-${String((count ?? 0) + 1).padStart(4, "0")}`;

    const { data: patient, error: insertError } = await supabase
      .from("patients")
      .insert({
        full_name: fullName,
        dob: dob || null,
        gender: gender || null,
        phone: phone || null,
        patient_code: code,
        doctor_id: user.id,
      })
      .select("id")
      .single();

    if (insertError) {
      setError(insertError.message);
      setLoading(false);
      return;
    }
    if (patient) router.push(`/patients/${patient.id}`);
  }

  const inputClass =
    "w-full px-3 py-2.5 text-sm border border-slate-200 rounded-lg bg-white outline-none focus:ring-2 focus:ring-sky-500/50 focus:border-sky-400 transition-all";
  const labelClass = "block text-sm font-medium text-slate-700 mb-1.5";

  return (
    <form onSubmit={handleSubmit} className="space-y-4 max-w-md">
      <div>
        <label className={labelClass}>Бүтэн нэр *</label>
        <input
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          placeholder="Овог Нэр"
          className={inputClass}
          required
        />
      </div>
      <div>
        <label className={labelClass}>Төрсөн он сар өдөр</label>
        <input
          type="date"
          value={dob}
          onChange={(e) => setDob(e.target.value)}
          className={inputClass}
        />
      </div>
      <div>
        <label className={labelClass}>Хүйс</label>
        <select
          value={gender}
          onChange={(e) => setGender(e.target.value)}
          className={inputClass}
        >
          <option value="">Сонгох</option>
          <option value="male">Эрэгтэй</option>
          <option value="female">Эмэгтэй</option>
          <option value="other">Бусад</option>
        </select>
      </div>
      <div>
        <label className={labelClass}>Утасны дугаар</label>
        <input
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          placeholder="9900-0000"
          className={inputClass}
        />
      </div>
      {error && <p className="text-xs text-red-500">{error}</p>}
      <button
        type="submit"
        disabled={loading}
        className="px-5 py-2.5 text-sm font-semibold text-white bg-sky-600 rounded-lg hover:bg-sky-700 disabled:opacity-50 transition-colors shadow-sm"
      >
        {loading ? "Хадгалж байна..." : "Бүртгэх"}
      </button>
    </form>
  );
}
