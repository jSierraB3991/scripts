package frameworks

import (
	"context"
	"fmt"
	"log"

	"github.com/tmc/langchaingo/llms"
	"github.com/tmc/langchaingo/llms/ollama"
)

type LangChainAgent struct {
	systemPrompt string
}

func NewLangChainAgent(systemPrompt string) *LangChainAgent {
	return &LangChainAgent{
		systemPrompt: systemPrompt,
	}
}

func (agent *LangChainAgent) GetName() string {
	return "LangChain Ollama Agent (qwen2.5 / qwen3.5)"
}

func (agent *LangChainAgent) RunChat(input string) {
	ctx := context.Background()

	// Inicializar LLM con Ollama
	llm, err := ollama.New(ollama.WithModel("qwen2.5:7b"))
	if err != nil {
		log.Fatalf("Error al inicializar Ollama con LangChain: %v", err)
	}

	// Construir prompt completo con system prompt y la entrada del usuario
	fullPrompt := fmt.Sprintf("System: %s\n\nUser: %s", agent.systemPrompt, input)

	completion, err := llms.GenerateFromSinglePrompt(ctx, llm, fullPrompt,
		llms.WithTemperature(0.1),
		llms.WithTools(GetToolsLangChain()),
	)
	if err != nil {
		fmt.Printf("Error generando respuesta con LangChain: %v\n", err)
		return
	}

	fmt.Printf("\n\033[34mLangChain/Ollama\033[0m: %s\n", completion)
}
