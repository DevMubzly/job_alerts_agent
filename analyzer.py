from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from langchain_chroma import Chroma 
from langchain_community.embeddings import SentenceTransformerEmbeddings

from cv_processor import get_cv_retriever
from config import config

class JobAnalysis(BaseModel):
    is_match: bool = Field(description="True if the job is a good match for the CV, False otherwise.")
    score: int = Field(description="A score from 1 to 100 indicating the match quality.")
    reason: str = Field(description="A very concise, one-sentence explanation of why the job is or is not a good match.")
    company: str = Field(description="The name of the company hiring for the role.")
    role: str = Field(description="The job title or role being offered, e.g. 'Backend Developer'.")

def analyze_job_posting(job_description: str) -> dict:
    llm = ChatGroq(model_name='llama-3.3-70b-versatile', temperature=0, groq_api_key=config.GROQ_API_KEY)
    
    parser = JsonOutputParser(pydantic_object=JobAnalysis)

    template = """
    You are an expert career assistant. Your task is to analyze a job description and determine if it's a good match for the provided CV context.

    Use the following CV context and job description to make your analysis.
    IMPORTANT: Respond with only the JSON object that matches the requested format. Do not include any other text, commentary, or preamble.

    CV Context:
    {cv_context}
    Job Description:
    {job_description}

    {format_instructions}
    """
    prompt = ChatPromptTemplate.from_template(
        template, 
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )

    cv_retriever = get_cv_retriever()

    chain = prompt | llm | parser

    relevant_chunks = cv_retriever.invoke(job_description)
    cv_context_str = "\n---\n".join([chunk.page_content for chunk in relevant_chunks])

    print("--- Analyzing Job Posting ---")
    response = chain.invoke({
        "cv_context": cv_context_str,
        "job_description": job_description
    })

    return response

if __name__ == '__main__':
    sample_job_desc = "We are looking for a Python developer with experience in FastAPI and LangChain to build AI applications."
    
    analysis_result = analyze_job_posting(sample_job_desc)
    
    print("\n--- Analysis Result ---")
    print(f"Is it a Match: {analysis_result.get('is_match')}")
    print(f"Score: {analysis_result.get('score')}/100")
    print(f"Reason: {analysis_result.get('reason')}")