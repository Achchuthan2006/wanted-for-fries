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
user_problem_statement: "Polish passes (V1.0/V1.1/V2.0 Magic Pass) for 'Wanted for Fries: Angel the Stunt Driver' — improve quality/delight without adding random mechanics or rewriting working systems."

backend:
  - task: "Radio chatter endpoint (/api/radio) after adding emotive interjections"
    implemented: true
    working: true
    file: "backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: false
    status_history:
        - working: "NA"
          agent: "main"
          comment: "Added 5 emotive interjections (sigh/stifled laugh/etc.) to INTERJECTIONS list. Data-only change; endpoint schema unchanged. Verified via curl that POST /api/radio returns valid RadioResponse (line/source/stage/callsign/interjection) for all phases. Needs regression test across phases (serious/confused/exhausted/existential) + legacy aliases (early/mid/late) + scores endpoints."
        - working: true
          agent: "testing"
          comment: "✅ REGRESSION TEST PASSED. Comprehensive testing completed: (1) POST /api/radio tested with all 4 phases (serious/confused/exhausted/existential) - all returned valid RadioResponse schema with non-empty line, valid source (scripted/ai), correct stage, non-empty callsign, and interjection as string. (2) Legacy aliases (early->serious, mid->confused, late->existential) all mapped correctly. (3) Called /api/radio 15 times - all succeeded, exercised random scripted(10)/AI(5) branch and interjection chance (1/15=6.7%). (4) POST /api/scores returned valid ScoreRecord with uuid id, player, distance, fries, timestamp. (5) GET /api/scores/top returned sorted array (max 10) by distance descending, submitted score appeared. No 5xx errors, no schema mismatches, no missing fields. Data-only change (added emotive interjections) did not break any functionality."

metadata:
  created_by: "main_agent"
  version: "2.0"
  test_sequence: 1
  run_ui: false

test_plan:
  current_focus:
    - "Radio chatter endpoint (/api/radio) after adding emotive interjections"
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

agent_communication:
    - agent: "main"
      message: "Only backend change this pass is data-only additions to the INTERJECTIONS list in server.py. Please regression-test POST /api/radio for phases serious/confused/exhausted/existential and legacy aliases early/mid/late (each must return a non-empty line, valid stage, valid callsign, and interjection is a string). Also smoke-test POST /api/scores and GET /api/scores/top. Do NOT test frontend."
    - agent: "testing"
      message: "✅ Regression testing complete. All backend endpoints working correctly after data-only change. Tested 10 scenarios: 4 phases, 3 legacy aliases, 15 random calls, scores submit, and scores top. All passed with valid schemas. No errors detected. Backend is stable and ready."
