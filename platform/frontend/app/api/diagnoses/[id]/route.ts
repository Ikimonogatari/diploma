import { NextRequest, NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export async function GET(
  _request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params;
  const supabase = await createClient();
  const { data: diagnosis, error } = await supabase
    .from("diagnoses")
    .select("*, patients(full_name, patient_code)")
    .eq("id", id)
    .single();
  if (error || !diagnosis) {
    return NextResponse.json({ error: "Not found" }, { status: 404 });
  }

  let imageUrl: string | null = null;
  let gradcamUrl: string | null = null;
  if (diagnosis.image_path) {
    imageUrl = supabase.storage
      .from("images")
      .getPublicUrl(diagnosis.image_path).data.publicUrl;
  }
  if (diagnosis.gradcam_path) {
    gradcamUrl = supabase.storage
      .from("images")
      .getPublicUrl(diagnosis.gradcam_path).data.publicUrl;
  }

  return NextResponse.json({ ...diagnosis, imageUrl, gradcamUrl });
}
