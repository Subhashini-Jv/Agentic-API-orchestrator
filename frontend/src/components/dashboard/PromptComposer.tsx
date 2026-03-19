import { ChangeEvent, FormEvent, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Zap, Send, RefreshCw, XCircle, ChevronRight, LayoutGrid } from "lucide-react";
import { cn } from "../../lib/utils";

interface PromptComposerProps {
  loading: boolean;
  onSubmit: (prompt: string, context: Record<string, unknown>) => Promise<void>;
}

const EXAMPLE_PROMPT = "Reroute shipment SHP-1001 if heavy rain is detected near Chicago.";

const SCENARIOS = [
  {
    key: "weather_reroute",
    label: "Weather reroute",
    prompt: "Reroute shipment SHP-1001 if heavy rain is detected near Chicago.",
    context: {
      shipment_id: "SHP-1001",
      location: "Chicago",
      origin: "-87.6298,41.8781",
      destination: "-74.0060,40.7128",
      weather_override: "rain"
    }
  },
  {
    key: "storm_diversion",
    label: "Storm diversion",
    prompt: "Reroute shipment SHP-2048 if storm conditions are detected near Denver.",
    context: {
      shipment_id: "SHP-2048",
      location: "Denver",
      origin: "-104.9903,39.7392",
      destination: "-118.2437,34.0522",
      weather_override: "storm"
    }
  },
  {
    key: "clear_weather_hold",
    label: "Clear weather check",
    prompt: "Check weather for shipment SHP-4021 and keep route if no bad weather is found.",
    context: {
      shipment_id: "SHP-4021",
      location: "Austin",
      origin: "-97.7431,30.2672",
      destination: "-95.3698,29.7604",
      weather_override: "clear"
    }
  },
  {
    key: "jira_slack_updates",
    label: "Jira to Slack updates",
    prompt: "Send Jira OPS updates to Slack when severe weather reroutes shipment SHP-2048.",
    context: {
      shipment_id: "SHP-2048",
      location: "Denver",
      origin: "-104.9903,39.7392",
      destination: "-118.2437,34.0522",
      weather_override: "storm",
      project_key: "OPS",
      jql: "project = OPS ORDER BY updated DESC",
      slack_channel: "#ops-alerts",
      slack_text: "Automated routing and Jira update summary ready."
    }
  }
];

export function PromptComposer({ loading, onSubmit }: PromptComposerProps) {
  const [prompt, setPrompt] = useState(EXAMPLE_PROMPT);
  const [shipmentId, setShipmentId] = useState("SHP-1001");
  const [location, setLocation] = useState("Chicago");
  const [origin, setOrigin] = useState("-87.6298,41.8781");
  const [destination, setDestination] = useState("-74.0060,40.7128");
  const [weatherOverride, setWeatherOverride] = useState("rain");
  const [useCrew, setUseCrew] = useState(false);
  const [selectedScenario, setSelectedScenario] = useState("weather_reroute");

  function buildContext() {
    return {
      shipment_id: shipmentId,
      location,
      origin,
      destination,
      weather_override: weatherOverride,
      use_crew: useCrew
    };
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onSubmit(prompt, buildContext());
  }

  function applyScenario(scenarioKey: string) {
    const scenario = SCENARIOS.find((item) => item.key === scenarioKey);
    if (!scenario) return;
    setSelectedScenario(scenarioKey);
    setPrompt(scenario.prompt);
    setShipmentId(scenario.context.shipment_id);
    setLocation(scenario.context.location);
    setOrigin(scenario.context.origin);
    setDestination(scenario.context.destination);
    setWeatherOverride(scenario.context.weather_override);
  }

  function clearFields() {
    setPrompt("");
    setShipmentId("");
    setLocation("");
    setOrigin("");
    setDestination("");
    setWeatherOverride("clear");
    setUseCrew(false);
  }

  return (
    <motion.section 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="panel flex flex-col gap-8 p-10 border-white/5 bg-white/5 relative overflow-hidden group shadow-2xl"
    >
      <div className="absolute -top-32 -right-32 w-64 h-64 bg-citrus/5 rounded-full blur-[120px] pointer-events-none group-hover:bg-citrus/10 transition-all duration-700" />
      <div className="absolute -bottom-32 -left-32 w-64 h-64 bg-indigo-500/5 rounded-full blur-[120px] pointer-events-none group-hover:bg-indigo-500/10 transition-all duration-700" />

      <div className="flex flex-col md:flex-row md:items-center justify-between gap-8 relative z-10">
        <div className="flex items-center gap-5">
          <div className="p-5 rounded-3xl bg-gradient-to-br from-citrus/20 to-citrus/5 border border-citrus/20 shadow-xl shadow-citrus/5 backdrop-blur-xl">
            <Zap className="h-8 w-8 text-citrus animate-pulse" />
          </div>
          <div>
            <h2 className="text-3xl font-black tracking-tighter text-white leading-none uppercase">Neural <span className="text-citrus">Compose</span></h2>
            <p className="text-[11px] font-bold tracking-[0.3em] text-slate-500 uppercase mt-3 flex items-center gap-2">
              <span className="h-1 w-1 rounded-full bg-citrus animate-ping" />
              Direct Pipeline Injection
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3 bg-black/40 p-1.5 rounded-2xl border border-white/5 backdrop-blur-md">
          <div className="flex items-center gap-2 px-3 text-slate-500">
            <LayoutGrid className="h-4 w-4" />
            <span className="text-[10px] font-bold uppercase tracking-widest">Scenarios</span>
          </div>
          <select
            className="rounded-xl border-none bg-white/5 px-4 py-2 text-xs font-bold text-slate-300 outline-none transition-all hover:bg-white/10 uppercase tracking-widest min-w-[200px]"
            value={selectedScenario}
            onChange={(event) => applyScenario(event.target.value)}
            title="Select scenario"
          >
            {SCENARIOS.map((scenario) => (
              <option key={scenario.key} value={scenario.key} className="bg-slate-900">{scenario.label}</option>
            ))}
          </select>
          <button
            className="rounded-xl p-2.5 text-slate-500 transition hover:bg-rose-500/10 hover:text-rose-400"
            type="button"
            onClick={clearFields}
            disabled={loading}
            title="Clear fields"
          >
            <XCircle className="h-4 w-4" />
          </button>
        </div>
      </div>

      <form className="space-y-8 relative z-10" onSubmit={handleSubmit}>
        <div className="relative group/input">
           <div className="absolute -inset-1 bg-gradient-to-r from-citrus/20 to-indigo-500/20 rounded-[2rem] blur opacity-25 group-focus-within/input:opacity-100 transition duration-1000" />
           <div className="relative">
              <textarea
                className="w-full min-h-[160px] rounded-[1.5rem] border border-white/10 bg-black/60 p-8 text-white font-semibold text-xl shadow-2xl placeholder:text-slate-700 focus:border-citrus/30 focus:ring-0 outline-none transition-all resize-none leading-relaxed tracking-tight backdrop-blur-2xl"
                placeholder="Declare your orchestration intent..."
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                disabled={loading}
              />
              <div className="absolute bottom-6 right-6 flex items-center gap-4">
                <button
                  className={cn(
                    "flex items-center gap-3 rounded-2xl px-8 py-4 text-sm font-black uppercase tracking-[0.2em] transition-all active:scale-95 shadow-2xl",
                    loading || !prompt.trim() 
                      ? "bg-slate-800 text-slate-600 cursor-not-allowed border border-white/5" 
                      : "bg-citrus text-black hover:bg-white hover:shadow-citrus/20 shadow-citrus/10"
                  )}
                  type="submit"
                  disabled={loading || !prompt.trim()}
                >
                  {loading ? (
                    <>
                      <RefreshCw className="h-4 w-4 animate-spin" />
                      SYNTHESIZING...
                    </>
                  ) : (
                    <>
                      EXECUTE PIPELINE
                      <Send className="h-4 w-4" />
                    </>
                  )}
                </button>
              </div>
           </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 p-1 rounded-[2rem] bg-white/5 border border-white/5">
          <div className="lg:col-span-3 p-6 border-r border-white/5">
            <span className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.3em] text-slate-500 mb-5">
              <ChevronRight className="h-3 w-3 text-citrus" />
              Climate Override
            </span>
            <div className="grid grid-cols-3 gap-2">
              {["clear", "rain", "storm"].map((type) => (
                <button
                  key={type}
                  type="button"
                  onClick={() => setWeatherOverride(type)}
                  className={cn(
                    "px-1 py-3 rounded-xl border text-[10px] font-black uppercase tracking-widest transition-all",
                    weatherOverride === type 
                      ? "bg-citrus/20 border-citrus text-citrus shadow-lg shadow-citrus/10" 
                      : "bg-black/40 border-white/5 text-slate-600 hover:border-white/20"
                  )}
                >
                  {type}
                </button>
              ))}
            </div>
          </div>
          
          <div className="lg:col-span-9 p-6">
             <div className="flex items-center justify-between gap-2 mb-5">
              <span className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.3em] text-slate-500">
                <ChevronRight className="h-3 w-3 text-indigo-400" />
                Runtime Logistics Parameters
              </span>
              <button
                type="button"
                onClick={() => setUseCrew(!useCrew)}
                className={cn(
                  "flex items-center gap-2 px-3 py-1 rounded-lg border text-[9px] font-black uppercase tracking-widest transition-all",
                  useCrew 
                    ? "bg-amber-500/20 border-amber-500 text-amber-500 shadow-lg shadow-amber-500/10" 
                    : "bg-black/40 border-white/5 text-slate-600 hover:border-white/20"
                )}
              >
                CrewAI Mode {useCrew ? "ON" : "OFF"}
              </button>
            </div>
             <div className="grid grid-cols-2 gap-4">
                <input 
                  className="w-full rounded-xl border border-white/5 bg-black/40 p-4 text-xs font-bold text-slate-300 outline-none focus:border-indigo-500/50 transition-all placeholder:text-slate-700 uppercase tracking-widest"
                  value={shipmentId}
                  onChange={(e: ChangeEvent<HTMLInputElement>) => setShipmentId(e.target.value)}
                  placeholder="SHIPMENT_ID (e.g. SHP-1001)"
                />
                <input 
                  className="w-full rounded-xl border border-white/5 bg-black/40 p-4 text-xs font-bold text-slate-300 outline-none focus:border-indigo-500/50 transition-all placeholder:text-slate-700 uppercase tracking-widest"
                  value={location}
                  onChange={(e: ChangeEvent<HTMLInputElement>) => setLocation(e.target.value)}
                  placeholder="DEPLOYMENT_TARGET (e.g. Chicago)"
                />
             </div>
          </div>
        </div>
      </form>
    </motion.section>
  );
}
