import { NextRequest, NextResponse } from "next/server";
import { AgentFactory, FeedbackAgent } from "@/lib/ai-agents";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { 
      simulationId, 
      voiceAnalyses, 
      behavioralAnalyses, 
      semanticAnalyses, 
      digitalTwinResponses,
      duration 
    } = body;

    if (!simulationId) {
      return NextResponse.json(
        { error: "ID de simulation manquant" },
        { status: 400 }
      );
    }

    // En production, récupérer la simulation depuis la base de données
    // const simulation = await getSimulation(simulationId);
    // if (!simulation) {
    //   return NextResponse.json({ error: "Simulation non trouvée" }, { status: 404 });
    // }

    // Créer l'agent de feedback
    const feedbackAgent = AgentFactory.createFeedback();

    // Générer le rapport de feedback
    const feedbackReport = await feedbackAgent.generateFeedback(
      voiceAnalyses || [],
      behavioralAnalyses || [],
      semanticAnalyses || [],
      digitalTwinResponses || []
    );

    // Préparer les données de fin de simulation
    const simulationEnd = {
      id: simulationId,
      endTime: new Date().toISOString(),
      duration: duration || 0,
      status: "completed",
      feedback: feedbackReport,
      analytics: {
        voiceAnalyses: voiceAnalyses || [],
        behavioralAnalyses: behavioralAnalyses || [],
        semanticAnalyses: semanticAnalyses || [],
        digitalTwinResponses: digitalTwinResponses || []
      }
    };

    // En production, sauvegarder en base de données
    // await updateSimulation(simulationEnd);

    return NextResponse.json({
      success: true,
      simulationEnd,
      feedback: feedbackReport
    });

  } catch (error) {
    console.error("Erreur finalisation simulation:", error);
    return NextResponse.json(
      { error: "Erreur interne du serveur" },
      { status: 500 }
    );
  }
}

