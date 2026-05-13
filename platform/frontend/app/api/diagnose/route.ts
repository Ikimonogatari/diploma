import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export async function POST(request: NextRequest) {
  const supabase = await createClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const formData = await request.formData();
  const file = formData.get("file") as File | null;
  const patientId = formData.get("patientId") as string | null;
  const notes = formData.get("notes") as string | null;

  if (!file || !patientId) {
    return NextResponse.json(
      { error: "file and patientId required" },
      { status: 400 }
    );
  }

  const mlUrl = process.env.ML_API_URL ?? "http://localhost:8000";
  const mlForm = new FormData();
  mlForm.append("file", file);
  const mlRes = await fetch(`${mlUrl}/predict`, { method: "POST", body: mlForm });
  if (!mlRes.ok) {
    return NextResponse.json({ error: "ML service error" }, { status: 502 });
  }
  const mlData = await mlRes.json();

  const imgPath = `fundus/${user.id}/${Date.now()}_${file.name}`;
  const arrayBuf = await file.arrayBuffer();
  await supabase.storage.from("images").upload(imgPath, arrayBuf, {
    contentType: file.type,
  });

  const camPath = `gradcam/${user.id}/${Date.now()}_cam.png`;
  const camBuf = Buffer.from(mlData.gradcam_b64, "base64");
  await supabase.storage.from("images").upload(camPath, camBuf, {
    contentType: "image/png",
  });

  const { data: diagnosis, error } = await supabase
    .from("diagnoses")
    .insert({
      patient_id: patientId,
      doctor_id: user.id,
      image_path: imgPath,
      gradcam_path: camPath,
      predictions: mlData.predictions,
      top_labels: mlData.top_labels,
      notes: notes ?? null,
    })
    .select("id")
    .single();

  if (error) return NextResponse.json({ error: error.message }, { status: 500 });
  return NextResponse.json({ diagnosisId: diagnosis.id, ...mlData });
}
