import streamlit as st

from nova.app_config import NOVA_DATABASE_PATH
from nova.course_manager import CourseManager
from nova.orchestrator import NovaOrchestrator
from nova.vector_store import VectorStore


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Nova AI",
    page_icon="🎓",
    layout="wide",
)


# --------------------------------------------------
# Load Nova backend
# --------------------------------------------------

@st.cache_resource
def load_nova():
    vector_store = VectorStore(
        NOVA_DATABASE_PATH
    )

    orchestrator = NovaOrchestrator(
        vector_store
    )

    course_manager = CourseManager()

    return (
        vector_store,
        orchestrator,
        course_manager,
    )


vector_store, orchestrator, course_manager = (
    load_nova()
)


# --------------------------------------------------
# Helper functions
# --------------------------------------------------

def get_response_text(
    result,
):
    if not result["success"]:
        return (
            "Nova could not complete this request.\n\n"
            f"Error: {result['error']}"
        )

    agent_result = result.get(
        "result"
    )

    if not agent_result:
        return (
            "Nova completed the routing step, "
            "but no agent response was returned."
        )

    intent = result.get(
        "intent"
    )

    if intent == "course_qa":
        return (
            agent_result.get(
                "answer"
            )
            or "No answer was generated."
        )

    if intent == "homework":
        return (
            agent_result.get(
                "response"
            )
            or "No homework response was generated."
        )

    if intent == "summary":
        return (
            agent_result.get(
                "summary"
            )
            or "No summary was generated."
        )

    if intent == "qcm":
        return (
            agent_result.get(
                "formatted_qcm"
            )
            or "No QCM was generated."
        )

    if intent == "mock_exam":
        return (
            agent_result.get(
                "exam"
            )
            or "No mock exam was generated."
        )

    return (
        "Nova returned an unsupported "
        "response type."
    )


def get_sources(
    result,
):
    agent_result = result.get(
        "result"
    )

    if not agent_result:
        return []

    return agent_result.get(
        "sources",
        [],
    )


def render_sources(
    sources,
):
    if not sources:
        return

    with st.expander(
        f"Sources ({len(sources)})"
    ):
        for source in sources:
            document_id = (
                source.get(
                    "document_id",
                    "Unknown document",
                )
            )

            page_number = (
                source.get(
                    "page_number"
                )
            )

            chunk_id = (
                source.get(
                    "chunk_id",
                    "",
                )
            )

            source_label = (
                source.get(
                    "source",
                    "Source",
                )
            )

            st.markdown(
                (
                    f"**{source_label}**  \n"
                    f"Document: `{document_id}`  \n"
                    f"Page: `{page_number}`  \n"
                    f"Chunk: `{chunk_id}`"
                )
            )

            st.divider()


def render_assistant_message(
    message,
):
    st.markdown(
        message["content"]
    )

    intent = message.get(
        "intent"
    )

    if intent:
        st.caption(
            f"Nova route: {intent}"
        )

    render_sources(
        message.get(
            "sources",
            [],
        )
    )


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.title(
        "Nova AI"
    )

    st.caption(
        "University AI Assistant"
    )

    st.divider()

    st.subheader(
        "Course"
    )

    active_courses = (
        course_manager
        .get_active_courses()
    )

    course_options = {
        "Auto detect": None
    }

    for course in active_courses:
        display_name = (
            f"{course['name']} "
            f"({course['short_name']})"
        )

        course_options[
            display_name
        ] = course["id"]

    selected_course_name = (
        st.selectbox(
            "Select a course",
            options=list(
                course_options.keys()
            ),
        )
    )

    selected_course_id = (
        course_options[
            selected_course_name
        ]
    )

    st.divider()

    st.subheader(
        "Knowledge Base"
    )

    st.metric(
        "Indexed chunks",
        vector_store.count_chunks(),
    )

    st.caption(
        f"Database: {NOVA_DATABASE_PATH.name}"
    )

    st.divider()

    if st.button(
        "Clear conversation",
        use_container_width=True,
    ):
        st.session_state.messages = []

        st.rerun()


# --------------------------------------------------
# Main interface
# --------------------------------------------------

st.title(
    "Nova AI"
)

st.write(
    "Ask questions, get homework help, "
    "summarize course material, generate QCMs, "
    "or create mock exams."
)


# --------------------------------------------------
# Chat history
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


for message in (
    st.session_state.messages
):
    with st.chat_message(
        message["role"]
    ):
        if (
            message["role"]
            == "assistant"
        ):
            render_assistant_message(
                message
            )

        else:
            st.markdown(
                message["content"]
            )


# --------------------------------------------------
# Chat input
# --------------------------------------------------

prompt = st.chat_input(
    "Ask Nova something..."
)


if prompt:
    user_message = {
        "role": "user",
        "content": prompt,
    }

    st.session_state.messages.append(
        user_message
    )

    with st.chat_message(
        "user"
    ):
        st.markdown(
            prompt
        )

    with st.chat_message(
        "assistant"
    ):
        with st.spinner(
            "Nova is thinking..."
        ):
            result = (
                orchestrator.handle(
                    query=prompt,
                    course_id=(
                        selected_course_id
                    ),
                )
            )

        response_text = (
            get_response_text(
                result
            )
        )

        assistant_message = {
            "role": "assistant",
            "content": (
                response_text
            ),
            "intent": (
                result.get(
                    "intent"
                )
            ),
            "sources": (
                get_sources(
                    result
                )
            ),
        }

        st.session_state.messages.append(
            assistant_message
        )

        render_assistant_message(
            assistant_message
        )