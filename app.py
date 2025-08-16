import streamlit as st
from pathlib import Path
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq

st.set_page_config(page_title="LangChain: Chat with SQL DB", page_icon="🦜", layout="wide")
st.title("🦜 LangChain: Chat with SQL DB")

LOCALDB = "USE_LOCALDB"
MYSQLDB = "USE_MYSQLDB"

radio_opt=["Use SQLLite 3 Database - Student db", "Connect to you local database"]

selected_opt=st.sidebar.radio(label="Select Database", options=radio_opt)

if radio_opt.index(selected_opt)==1:
    db_uri=MYSQLDB
    mysql_host=st.sidebar.text_input("Enter your local database host", value="localhost")
    mysql_port=st.sidebar.text_input("Enter your local database port", value="3306")
    mysql_user=st.sidebar.text_input("Enter your local database user", value="newuser")
    mysql_password=st.sidebar.text_input("Enter your local database password", value="", type="password")
    mysql_db=st.sidebar.text_input("Enter your local database name", value="student")
else:
    db_uri=LOCALDB

groq_api_key=st.sidebar.text_input("Enter your GROQ API key", value="", type="password")

if not db_uri:
    st.sidebar.warning("Please enter a valid database URI.")

if not groq_api_key:
    st.sidebar.warning("Please enter a valid GROQ API key.")
    st.stop()  # Stop execution if no API key is provided

## LLM Model
llm = ChatGroq(groq_api_key=groq_api_key, model_name="llama3-8b-8192", streaming=True)

@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_port=None, mysql_user=None, mysql_password=None, mysql_db=None):
    if db_uri == LOCALDB:
        db_filepath = (Path(__file__).resolve().parent / "student.db").absolute()
        print(f"Using local database file at: {db_filepath}")

        creator = lambda: sqlite3.connect(f"file:{db_filepath}?mode=ro", uri=True)
        return SQLDatabase(create_engine("sqlite:///:memory:", creator=creator))
    
    elif db_uri == MYSQLDB:
        if not (mysql_host and mysql_port and mysql_user and mysql_password and mysql_db):
            st.sidebar.warning("Please enter all MySQL database connection details.")
            return None

        return SQLDatabase(create_engine(f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}"))

if db_uri==MYSQLDB:
    db=configure_db(db_uri, mysql_host, mysql_port, mysql_user, mysql_password, mysql_db)
else:
    db=configure_db(db_uri)


## toolkit 
toolkit=SQLDatabaseToolkit(db=db, llm=llm)

# Set verbose=True to see agent reasoning steps, or False for cleaner output
agent=create_sql_agent(llm=llm, toolkit=toolkit, verbose=True, agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION, handle_parsing_errors=True)

# Initialize session state for messages
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "How can I help you query the database?"}]

# Clear message history button
if st.sidebar.button("Clear message history"):
    st.session_state.messages = [{"role": "assistant", "content": "How can I help you query the database?"}] 

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query = st.chat_input("What do you want to ask the database?")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback = StreamlitCallbackHandler(st.container())
        try:
            response = agent.run(user_query, callbacks=[streamlit_callback])
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.write(response)
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})