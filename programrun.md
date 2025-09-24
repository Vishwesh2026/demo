# Open NEW Command Prompt as Administrator
cd "D:\PROJECTS\insider threat detection\Enterprise Wireless LAN Health Monitor Dashboard\backend"

# Activate virtual environment
venv\Scripts\activate

# Start FastAPI server
python -m uvicorn main:socket_app --reload --host 0.0.0.0 --port 8000



# For the Front-end open the second terminal 
npm start




# Terminal 2 - Monitors
# Go back to backend directory and run with -m flag:
cd "D:\PROJECTS\insider threat detection\Enterprise Wireless LAN Health Monitor Dashboard\backend"
venv\Scripts\activate
python -m monitors.run_all_monitors





# prompts and questions to ask about the project 

so what if the interview asks about , what are future enhancement for this project for making it from the current Implementation to the Enterprise Grade . So I need to specify everything in detailed like what I am implementing and how I am implementing and what are techniques I am using in it and also the algorithms using in it and should specify everything in detail so that they could understand everything in clear and should not have any doubts