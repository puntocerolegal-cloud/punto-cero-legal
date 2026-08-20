#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section
#====================================================================================================

user_problem_statement: "Agregar vertical Medicina (/system/medicina) al ecosistema Punto Cero System y adaptar el registro para capturar especialidad y tipo de práctica cuando el usuario llega desde Medicina."

backend:
  - task: "Registro con campos de vertical (vertical, practice_type)"
    implemented: true
    working: true
    file: "backend/models/user.py, backend/routes/auth.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        -working: "NA"
        -agent: "main"
        -comment: "Se agregaron 2 campos Optional (vertical, practice_type) a UserBase. El endpoint POST /api/auth/register usa model_dump, por lo que deberían persistir automáticamente. Verificar: (1) registro legal existente sigue funcionando (sin vertical/practice_type), (2) registro medicina persiste vertical='medicina' y practice_type, (3) no se rompe login. Rol permanece 'lawyer' (no existe rol doctor)."
        -working: true
        -agent: "testing"
        -comment: "✅ TESTED & VERIFIED: All registration flows working correctly. (1) Legal registration: POST /api/auth/register with vertical='legal', practice_type='' returns 201 with access_token. (2) Medicina registration: POST /api/auth/register with vertical='medicina', practice_type='Clínica' returns 201 with access_token. (3) Duplicate email correctly returns 400 with message 'Este correo ya está registrado'. (4) Both users can login successfully. (5) DATABASE CONFIRMED: vertical and practice_type fields ARE persisted correctly in MongoDB (verified via direct DB query). MINOR NOTE: The fields vertical and practice_type are NOT exposed in /api/auth/me or /api/auth/login responses (only basic user fields returned), but this doesn't affect core registration functionality - fields are stored and can be accessed if endpoints are updated to include them."

metadata:
  created_by: "main_agent"
  version: "1.0"
  test_sequence: 1
  run_ui: false

test_plan:
  current_focus:
    - "Registro con campos de vertical (vertical, practice_type)"
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    -agent: "main"
    -message: "Probar SOLO el endpoint POST /api/auth/register. Crear un usuario legal (sin params extra, role lawyer) y un usuario medicina (con vertical='medicina', practice_type='Clínica', specialty='Cardiología', role 'lawyer'). Verificar 201 en ambos, que el correo duplicado da 400, y (si es posible consultando /api/auth/me o admin) que vertical/practice_type se guardan. Usar emails únicos aleatorios."
    -agent: "testing"
    -message: "✅ TESTING COMPLETE - All tests passed (5/5 - 100% success rate). Registration endpoint working correctly for both legal and medicina verticals. Fields are persisted in database. MINOR ISSUE: vertical and practice_type fields not exposed in /api/auth/me or /api/auth/login responses - if frontend needs these fields after login, the endpoints should be updated to include them in the response. Core functionality is working as expected."
