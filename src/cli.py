<<<<<<< HEAD
"""CLI: Interfaz de línea de comandos."""
=======
"""CLI: Interactive command-line interface for Agent_Autonomous."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95

import os
import sys
import uuid
import argparse
from pathlib import Path

<<<<<<< HEAD
sys.path.insert(0, str(Path(__file__).parent))

from agent import Agent, Config
from providers import get_provider, list_providers
=======
# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from agent import Agent, Config
from providers import get_provider, list_providers, list_models, OpenRouterProvider
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
from memory import get_memory


class CLI:
<<<<<<< HEAD
    BANNER = """
=====================================
  Agent_Autonomous v0.1
  Agente IAAutónomo
  Patrón Plan-And-Act + Critic
=====================================
"""
    
    def __init__(self, session_id=None):
=======
    """Interactive CLI for Agent."""
    
    BANNER = """
╔══════════════════════════════════════╗
║     🤖 Agent_Autonomous v0.1     ║
║     Autonomous AI Agent            ║
║     Plan-And-Act + Critic          ║
╚══════════════════════════════════════╝
"""
    
    def __init__(self, session_id: str = None):
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        self.session_id = session_id or str(uuid.uuid4())[:8]
        self.provider = get_provider()
        self.config = Config(verbose=True)
        self.agent = None
        self.memory = get_memory()
    
<<<<<<< HEAD
    def run(self, goal):
        self.agent = Agent(provider=self.provider, config=self.config, session_id=self.session_id)
        return self.agent.run(goal)
    
    def chat(self):
        print(self.BANNER)
        print(f"Session: {self.session_id}")
        print(f"Provider: {type(self.provider).__name__}")
        print("\nIngresa goals o /help para comandos\n")
=======
    def run(self, goal: str) -> str:
        """Run agent with goal."""
        self.agent = Agent(
            provider=self.provider,
            config=self.config,
            session_id=self.session_id
        )
        return self.agent.run(goal)
    
    def chat(self):
        """Interactive chat loop."""
        print(self.BANNER)
        print(f"Session: {self.session_id}")
        print(f"Provider: {type(self.provider).__name__}")
        print("\nEnter goals or /help for commands\n")
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        
        while True:
            try:
                user = input("agent> ").strip()
                if not user:
                    continue
                
<<<<<<< HEAD
=======
                # Commands
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
                if user.startswith("/"):
                    self._handle_cmd(user)
                elif user == "exit":
                    break
                else:
                    result = self.run(user)
                    print(f"\n{result}\n")
            
<<<<<<< HEAD
            except (KeyboardInterrupt, EOFError):
                break
        
        print("\n¡Adiós!")
    
    def _handle_cmd(self, cmd):
=======
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        print("\n👋 Goodbye!")
    
    def _handle_cmd(self, cmd: str):
        """Handle CLI command."""
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        parts = cmd.split()
        name = parts[0]
        
        if name == "/help":
            print("""
<<<<<<< HEAD
Comandos:
  /run <goal>     Ejecutar goal
  /session        Mostrar session ID
  /provider      Mostrar provider
  /models        Listar modelos
  /history       Mostrar historial
  /clear         Limpiar historial
  /help          Mostrar ayuda
  /exit          Salir
            """)
=======
Commands:
  /run <goal>     Execute goal
  /session        Show session ID
  /provider      Show provider
  /models       List models
  /history      Show history
  /clear        Clear history
  /help         Show this help
  /exit         Exit
            """)
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        elif name == "/run":
            if len(parts) > 1:
                goal = " ".join(parts[1:])
                result = self.run(goal)
                print(f"\n{result}\n")
            else:
<<<<<<< HEAD
                print("Uso: /run <goal>")
        elif name == "/session":
            print(f"Session: {self.session_id}")
=======
                print("Usage: /run <goal>")
        
        elif name == "/session":
            print(f"Session: {self.session_id}")
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        elif name == "/provider":
            print(f"Provider: {type(self.provider).__name__}")
            if hasattr(self.provider, "model"):
                print(f"Model: {self.provider.model}")
<<<<<<< HEAD
        elif name == "/history":
            history = self.memory.get_history(self.session_id)
            print(f"\n{history or '(sin historial)'}\n")
        elif name == "/clear":
            self.memory.clear(self.session_id)
            print("Historial limpiado")
        else:
            print(f"Comando desconocido: {cmd}")


def main():
    parser = argparse.ArgumentParser(description="Agent_Autonomous CLI")
    parser.add_argument("goal", nargs="?", help="Goal a ejecutar")
    parser.add_argument("--session", "-s", help="Session ID")
    parser.add_argument("--provider", "-p", default="openrouter", help="Provider")
=======
        
        elif name == "/models":
            for p in list_providers():
                print(f"\n{p}:")
                for m in list_models(p):
                    print(f"  - {m}")
        
        elif name == "/history":
            history = self.memory.get_history(self.session_id)
            print(f"\n{history or '(no history)'}\n")
        
        elif name == "/clear":
            self.memory.clear(self.session_id)
            print("History cleared")
        
        else:
            print(f"Unknown command: {cmd}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Agent_Autonomous CLI")
    parser.add_argument("goal", nargs="?", help="Goal to execute")
    parser.add_argument("--session", "-s", help="Session ID")
    parser.add_argument("--provider", "-p", default="openrouter", help="Provider name")
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
    parser.add_argument("--model", "-m", help="Model name")
    parser.add_argument("--iterations", "-i", type=int, default=20, help="Max iterations")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    args = parser.parse_args()
    
<<<<<<< HEAD
    if args.provider:
        os.environ["LLM_PROVIDER"] = args.provider
    
    cli = CLI(session_id=args.session)
    
    if args.goal:
        result = cli.run(args.goal)
        print(result)
    else:
=======
    # Set environment
    if args.provider:
        os.environ["LLM_PROVIDER"] = args.provider
    
    # Create CLI
    cli = CLI(session_id=args.session)
    
    if args.goal:
        # Single run
        os.environ["LLM_PROVIDER"] = args.provider
        result = cli.run(args.goal)
        print(result)
    else:
        # Interactive
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        cli.chat()


if __name__ == "__main__":
    main()