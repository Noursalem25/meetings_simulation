import { NextRequest, NextResponse } from "next/server";
import { AgentFactory, VoiceAnalysisAgent, BehavioralAnalysisAgent, SemanticAnalysisAgent } from "@/lib/ai-agents";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { 
      simulationId, 
      message, 
      audioData, 
      videoData, 
      previousAnalyses 
    } = body;

    if (!simulationId || !message) {
      return NextResponse.json(
        { error: "Paramètres manquants" },
        { status: 400 }
      );
    }

    // En production, récupérer la simulation depuis la base de données
    // const simulation = await getSimulation(simulationId);
    // if (!simulation) {
    //   return NextResponse.json({ error: "Simulation non trouvée" }, { status: 404 });
    // }

    // Créer les agents d'analyse
    const voiceAgent = AgentFactory.createVoiceAnalysis();
    const behavioralAgent = AgentFactory.createBehavioralAnalysis();
    const semanticAgent = AgentFactory.createSemanticAnalysis();

    // Analyser les données si disponibles
    let voiceAnalysis = null;
    let behavioralAnalysis = null;
    let semanticAnalysis = null;

    if (audioData) {
      // Convertir les données audio si nécessaire
      const audioArray = new Float32Array(audioData);
      voiceAnalysis = voiceAgent.analyzeVoice(audioArray, 1.0); // 1 seconde de durée
    }

    if (videoData) {
      // Convertir les données vidéo si nécessaire
      const imageData = new ImageData(
        new Uint8ClampedArray(videoData.data),
        videoData.width,
        videoData.height
      );
      behavioralAnalysis = behavioralAgent.analyzeBehavior(
        imageData,
        previousAnalyses?.behavioral
      );
    }

    // Analyser le contenu sémantique du message
    semanticAnalysis = await semanticAgent.analyzeSemantics(message);

    // En production, utiliser l'agent digital twin de la simulation
    // const digitalTwinAgent = simulation.digitalTwinAgent;
    // const aiResponse = await digitalTwinAgent.generateResponse(message);

    // Simulation de réponse IA pour le moment
    const aiResponse = {
      text: "Merci pour ces informations. Pouvez-vous me donner plus de détails sur votre approche ?",
      emotion: "neutral" as const,
      gesture: "listening" as const,
      context: "meeting",
      timestamp: Date.now()
    };

    // Préparer la réponse
    const response = {
      success: true,
      aiResponse,
      analyses: {
        voice: voiceAnalysis,
        behavioral: behavioralAnalysis,
        semantic: semanticAnalysis
      },
      timestamp: new Date().toISOString()
    };

    return NextResponse.json(response);

  } catch (error) {
    console.error("Erreur traitement message:", error);
    return NextResponse.json(
      { error: "Erreur interne du serveur" },
      { status: 500 }
    );
  }
}

