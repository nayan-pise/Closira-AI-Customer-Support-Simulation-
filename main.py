import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from agent import ClosiraAgent

load_dotenv()
console = Console()

def main():
    console.print(Panel.fit("[bold green]Welcome to the Closira AI Customer Support Simulation[/bold green]"))
    console.print("Type 'exit' or 'quit' to end the session and generate a summary.\n")
    
    try:
        agent = ClosiraAgent()
    except Exception as e:
        console.print(f"[bold red]Error initializing agent:[/bold red] {e}")
        return

    while True:
        user_input = Prompt.ask("[bold blue]Customer[/bold blue]")
        
        if user_input.strip().lower() in ['exit', 'quit']:
            break
            
        try:
            with console.status("[bold yellow]AI is typing...[/bold yellow]"):
                response = agent.process_message(user_input)
                
            console.print(f"\n[bold magenta]AI Agent:[/bold magenta] {response.response_text}")
            
            # Print debug info
            debug_info = f"Escalation Flag: {response.escalation_flag}"
            if response.escalation_reason:
                debug_info += f"\nReason: {response.escalation_reason}"
            if response.qualification_data:
                debug_info += f"\nQual Data: {response.qualification_data.model_dump_json(exclude_none=True)}"
                
            console.print(Panel(debug_info, title="System State (Debug)", border_style="dim"))
            
            if response.escalation_flag:
                console.print("\n[bold red]*** ESCALATION TRIGGERED. HANDING OFF TO HUMAN. ***[/bold red]\n")
                break
                
        except Exception as e:
            console.print(f"[bold red]An error occurred:[/bold red] {e}")
            break

    console.print("\n[bold green]Generating Conversation Summary...[/bold green]")
    try:
        with console.status("[bold yellow]Summarizing...[/bold yellow]"):
            summary = agent.generate_summary()
            
        console.print(Panel(
            f"[bold]Intent:[/bold] {summary.customer_intent}\n"
            f"[bold]Details:[/bold] {summary.key_details}\n"
            f"[bold]SOP Gaps:[/bold] {summary.sop_gaps_identified}\n"
            f"[bold]Next Action:[/bold] {summary.recommended_next_action}",
            title="Conversation Summary",
            border_style="green"
        ))
    except Exception as e:
        console.print(f"[bold red]Error generating summary:[/bold red] {e}")

if __name__ == "__main__":
    main()
