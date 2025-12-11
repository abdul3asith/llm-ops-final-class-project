// import CameraPanel from "@/components/cameraPanel";
import ActionBar from "@/components/actionBar";
import GestureStatus from "@/components/gestureStatus";
import OutputPanel from "@/components/outputPanel";

export default function Home() {
  return (
    <main className="min-h-screen flex flex-col bg-slate-950 text-slate-100">
      
      {/* Header */}
      <header className="border-b border-slate-800 px-6 py-4">
        <h1 className="text-2xl font-semibold">Virtual Smart Board</h1>
        <p className="text-sm text-slate-400 mt-1">
          AI Gesture-Based Educational Assistive Tool
        </p>
      </header>

      {/* Main Layout */}
      <div className="flex-1 flex flex-col gap-4 p-6">
        {/* <CameraPanel /> */}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <GestureStatus />
          <OutputPanel />
        </div>
      </div>

      <ActionBar />
    </main>
  );
}
