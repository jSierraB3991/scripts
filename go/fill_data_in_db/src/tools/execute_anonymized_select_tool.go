package tools

import (
	"github.com/jsierra/fill_in_data/mcp"
)

// ExecuteAnonymizedSelectTool envuelve la función del paquete mcp para ser utilizada como tool del agente.
func ExecuteAnonymizedSelectTool(query string) string {
	return mcp.ExecuteAnonymizedSelect(query)
}
