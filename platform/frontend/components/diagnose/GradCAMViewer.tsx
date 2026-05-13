"use client";
import { useState } from "react";

interface GradCAMViewerProps {
  imageUrl: string;
  gradcamUrl: string;
}

export function GradCAMViewer({ imageUrl, gradcamUrl }: GradCAMViewerProps) {
  const [showGradcam, setShowGradcam] = useState(true);

  return (
    <div className="space-y-3">
      <div className="flex gap-2">
        <button
          onClick={() => setShowGradcam(false)}
          className={`text-xs px-3 py-1 rounded-full border transition-colors ${
            !showGradcam
              ? "bg-slate-900 text-white border-slate-900"
              : "text-slate-600 border-slate-300 hover:border-slate-500"
          }`}
        >
          Оригинал
        </button>
        <button
          onClick={() => setShowGradcam(true)}
          className={`text-xs px-3 py-1 rounded-full border transition-colors ${
            showGradcam
              ? "bg-slate-900 text-white border-slate-900"
              : "text-slate-600 border-slate-300 hover:border-slate-500"
          }`}
        >
          Grad-CAM
        </button>
      </div>
      <div className="w-full aspect-square max-w-sm bg-slate-100 rounded-lg overflow-hidden">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={showGradcam ? gradcamUrl : imageUrl}
          alt={showGradcam ? "Grad-CAM дулааны зураг" : "Fundus зураг"}
          className="w-full h-full object-contain"
          onError={(e) => {
            (e.target as HTMLImageElement).style.display = "none";
          }}
        />
      </div>
    </div>
  );
}
