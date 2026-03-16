"""
Advanced LangChain Integration for Virtual Herbal Garden
Implements RAG, AI Agents, and Knowledge Management for Botanical Research
"""

import os
import json
import asyncio
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import numpy as np

# LangChain Core
from langchain.llms import OpenAI, HuggingFacePipeline
from langchain.chat_models import ChatOpenAI, ChatAnthropic
from langchain.embeddings import (
    OpenAIEmbeddings, 
    HuggingFaceEmbeddings,
    HuggingFaceInstructEmbeddings
)

# LangChain Memory and Chains
from langchain.memory import ConversationBufferWindowMemory, ConversationSummaryMemory
from langchain.chains import (
    RetrievalQA, 
    ConversationalRetrievalChain,
    LLMChain,
    SequentialChain,
    ConversationChain
)
from langchain.chains.question_answering import load_qa_chain
from langchain.chains.summarize import load_summarize_chain

# LangChain Agents
from langchain.agents import (
    initialize_agent,
    AgentType,
    Tool,
    AgentExecutor,
    create_react_agent
)
from langchain.tools import BaseTool

# Vector Stores
from langchain.vectorstores import (
    Pinecone,
    Chroma,
    FAISS,
    Weaviate
)

# Document Processing
from langchain.document_loaders import (
    PyPDFLoader,
    TextLoader,
    CSVLoader,
    JSONLoader,
    WebBaseLoader
)
from langchain.text_splitter import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,
    TokenTextSplitter
)
from langchain.schema import Document, BaseRetriever

# Prompts and Output Parsers
from langchain.prompts import (
    PromptTemplate,
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    SystemMessagePromptTemplate,
    MessagesPlaceholder
)
from langchain.output_parsers import (
    StructuredOutputParser,
    ResponseSchema,
    PydanticOutputParser
)

# External APIs
import pinecone
import chromadb
import weaviate

# Scientific Libraries
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors
import pubchempy as pcp
import networkx as nx

# Pydantic Models
from pydantic import BaseModel, Field

# Custom Schemas
class PlantQuery(BaseModel):
    scientific_name: Optional[str] = Field(None, description="Scientific name of the plant")
    common_name: Optional[str] = Field(None, description="Common name of the plant")
    medicinal_use: Optional[str] = Field(None, description="Medicinal use or disease treated")
    ayush_system: Optional[str] = Field(None, description="AYUSH system (Ayurveda, Yoga, Unani, Siddha, Homeopathy)")
    active_compounds: Optional[List[str]] = Field(None, description="List of active compounds")
    
class PlantAnalysis(BaseModel):
    plant_identification: str = Field(description="Identified plant name")
    confidence_score: float = Field(description="Confidence score of identification")
    medicinal_properties: List[str] = Field(description="List of medicinal properties")
    traditional_uses: List[str] = Field(description="Traditional medicinal uses")
    active_compounds: List[str] = Field(description="Active chemical compounds")
    potential_interactions: List[str] = Field(description="Potential drug interactions")
    dosage_recommendations: str = Field(description="Recommended dosage")
    safety_considerations: List[str] = Field(description="Safety considerations and contraindications")

class ResearchSummary(BaseModel):
    title: str = Field(description="Research paper title")
    authors: List[str] = Field(description="List of authors")
    publication_year: int = Field(description="Year of publication")
    key_findings: List[str] = Field(description="Key research findings")
    methodology: str = Field(description="Research methodology")
    significance: str = Field(description="Clinical significance")

# Custom Tools for Botanical Research
class PlantDatabaseTool(BaseTool):
    name = "plant_database_search"
    description = "Search the comprehensive plant database for medicinal plants and their properties"
    
    def __init__(self, vectorstore):
        super().__init__()
        self.vectorstore = vectorstore
    
    def _run(self, query: str) -> str:
        """Search plant database"""
        try:
            docs = self.vectorstore.similarity_search(query, k=5)
            results = []
            for doc in docs:
                results.append(f"Plant: {doc.page_content[:200]}...")
            return "\n".join(results)
        except Exception as e:
            return f"Error searching plant database: {e}"
    
    async def _arun(self, query: str) -> str:
        """Async version of search"""
        return self._run(query)

class ChemicalCompoundTool(BaseTool):
    name = "chemical_analysis"
    description = "Analyze chemical compounds and their properties using RDKit and PubChem"
    
    def _run(self, compound_name: str) -> str:
        """Analyze chemical compound"""
        try:
            # Search PubChem
            compounds = pcp.get_compounds(compound_name, 'name')
            if not compounds:
                return f"No compounds found for {compound_name}"
            
            compound = compounds[0]
            
            # Get molecular properties
            mol = Chem.MolFromSmiles(compound.canonical_smiles)
            if mol:
                mw = Descriptors.MolWt(mol)
                logp = Descriptors.MolLogP(mol)
                hbd = Descriptors.NumHDonors(mol)
                hba = Descriptors.NumHAcceptors(mol)
                
                return f"""
                Compound: {compound_name}
                Molecular Weight: {mw:.2f} g/mol
                LogP: {logp:.2f}
                H-Bond Donors: {hbd}
                H-Bond Acceptors: {hba}
                SMILES: {compound.canonical_smiles}
                PubChem CID: {compound.cid}
                """
            else:
                return f"Could not analyze molecular structure for {compound_name}"
                
        except Exception as e:
            return f"Error analyzing compound {compound_name}: {e}"
    
    async def _arun(self, compound_name: str) -> str:
        return self._run(compound_name)

class ResearchPaperTool(BaseTool):
    name = "research_paper_search"
    description = "Search and summarize research papers on botanical and medicinal topics"
    
    def __init__(self, paper_vectorstore):
        super().__init__()
        self.paper_vectorstore = paper_vectorstore
    
    def _run(self, query: str) -> str:
        """Search research papers"""
        try:
            docs = self.paper_vectorstore.similarity_search(query, k=3)
            summaries = []
            for doc in docs:
                summaries.append(f"Research: {doc.page_content[:300]}...")
            return "\n\n".join(summaries)
        except Exception as e:
            return f"Error searching research papers: {e}"
    
    async def _arun(self, query: str) -> str:
        return self._run(query)

# Advanced LangChain Manager
class AdvancedLangChainManager:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.embeddings = None
        self.vectorstores = {}
        self.llm = None
        self.chat_model = None
        self.agents = {}
        self.chains = {}
        self.memory = {}
        self.tools = []
        
        # Initialize logging
        self.logger = logging.getLogger(__name__)
        
    async def initialize(self):
        """Initialize all LangChain components"""
        try:
            await self._setup_embeddings()
            await self._setup_llms()
            await self._setup_vectorstores()
            await self._setup_tools()
            await self._setup_agents()
            await self._setup_chains()
            await self._load_knowledge_base()
            
            self.logger.info("LangChain manager initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Error initializing LangChain manager: {e}")
            raise
    
    async def _setup_embeddings(self):
        """Setup embedding models"""
        if self.config.get('openai_api_key'):
            self.embeddings = OpenAIEmbeddings(
                openai_api_key=self.config['openai_api_key'],
                model="text-embedding-ada-002"
            )
        else:
            # Use Hugging Face embeddings as fallback
            self.embeddings = HuggingFaceInstructEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
    
    async def _setup_llms(self):
        """Setup language models"""
        if self.config.get('openai_api_key'):
            self.llm = OpenAI(
                openai_api_key=self.config['openai_api_key'],
                temperature=0.1,
                max_tokens=1000
            )
            self.chat_model = ChatOpenAI(
                openai_api_key=self.config['openai_api_key'],
                model_name="gpt-4",
                temperature=0.1
            )
        elif self.config.get('anthropic_api_key'):
            self.chat_model = ChatAnthropic(
                anthropic_api_key=self.config['anthropic_api_key'],
                model="claude-3-sonnet-20240229"
            )
        else:
            # Use Hugging Face model as fallback
            from transformers import pipeline
            hf_pipeline = pipeline(
                "text-generation",
                model="microsoft/DialoGPT-medium",
                device=0 if torch.cuda.is_available() else -1
            )
            self.llm = HuggingFacePipeline(pipeline=hf_pipeline)
    
    async def _setup_vectorstores(self):
        """Setup vector databases"""
        try:
            # Pinecone setup
            if self.config.get('pinecone_api_key'):
                pinecone.init(
                    api_key=self.config['pinecone_api_key'],
                    environment=self.config['pinecone_environment']
                )
                
                # Create or connect to plant database index
                index_name = "herbal-garden-plants"
                if index_name not in pinecone.list_indexes():
                    pinecone.create_index(
                        name=index_name,
                        dimension=1536,  # OpenAI embedding dimension
                        metric="cosine"
                    )
                
                self.vectorstores['plants'] = Pinecone.from_existing_index(
                    index_name, self.embeddings
                )
                
                # Create research papers index
                papers_index = "herbal-garden-papers"
                if papers_index not in pinecone.list_indexes():
                    pinecone.create_index(
                        name=papers_index,
                        dimension=1536,
                        metric="cosine"
                    )
                
                self.vectorstores['papers'] = Pinecone.from_existing_index(
                    papers_index, self.embeddings
                )
            
            else:
                # Use Chroma as fallback
                self.vectorstores['plants'] = Chroma(
                    collection_name="plants",
                    embedding_function=self.embeddings,
                    persist_directory="./chroma_plants"
                )
                
                self.vectorstores['papers'] = Chroma(
                    collection_name="papers",
                    embedding_function=self.embeddings,
                    persist_directory="./chroma_papers"
                )
                
        except Exception as e:
            self.logger.error(f"Error setting up vector stores: {e}")
    
    async def _setup_tools(self):
        """Setup custom tools for agents"""
        self.tools = [
            PlantDatabaseTool(self.vectorstores['plants']),
            ChemicalCompoundTool(),
            ResearchPaperTool(self.vectorstores['papers'])
        ]
    
    async def _setup_agents(self):
        """Setup AI agents for different tasks"""
        
        # Plant Identification Agent
        plant_identification_prompt = """
        You are a botanical expert specializing in medicinal plant identification and analysis.
        Your role is to help identify plants and provide comprehensive information about their
        medicinal properties, traditional uses, and scientific research.
        
        Available tools:
        - plant_database_search: Search the plant database
        - chemical_analysis: Analyze chemical compounds
        - research_paper_search: Find relevant research papers
        
        Always provide evidence-based information and cite relevant research when available.
        Include safety considerations and potential contraindications.
        """
        
        self.agents['plant_expert'] = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.REACT_DOCSTORE,
            verbose=True,
            max_iterations=5
        )
        
        # Research Assistant Agent
        research_prompt = """
        You are a research assistant specializing in botanical and pharmaceutical research.
        Help users understand complex research papers, analyze experimental data,
        and connect findings to practical applications in traditional medicine.
        """
        
        self.agents['research_assistant'] = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.REACT_DOCSTORE,
            verbose=True
        )
    
    async def _setup_chains(self):
        """Setup specialized chains for different tasks"""
        
        # Plant Analysis Chain
        plant_analysis_prompt = PromptTemplate(
            input_variables=["plant_name", "context"],
            template="""
            Analyze the following medicinal plant: {plant_name}
            
            Context from database: {context}
            
            Provide a comprehensive analysis including:
            1. Scientific classification and identification
            2. Medicinal properties and active compounds
            3. Traditional uses in AYUSH systems
            4. Modern scientific research findings
            5. Dosage recommendations and preparation methods
            6. Safety considerations and contraindications
            7. Quality control and authentication methods
            
            Analysis:
            """
        )
        
        self.chains['plant_analysis'] = LLMChain(
            llm=self.llm,
            prompt=plant_analysis_prompt,
            output_key="analysis"
        )
        
        # Research Summarization Chain
        research_summary_prompt = PromptTemplate(
            input_variables=["research_text"],
            template="""
            Summarize the following botanical research paper:
            
            {research_text}
            
            Provide a structured summary including:
            1. Research objectives and hypothesis
            2. Methodology and experimental design
            3. Key findings and results
            4. Clinical significance and implications
            5. Limitations and future research directions
            
            Summary:
            """
        )
        
        self.chains['research_summary'] = LLMChain(
            llm=self.llm,
            prompt=research_summary_prompt
        )
        
        # Conversational QA Chain with Memory
        self.memory['conversation'] = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=True,
            k=10
        )
        
        self.chains['conversational_qa'] = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vectorstores['plants'].as_retriever(search_kwargs={"k": 5}),
            memory=self.memory['conversation'],
            return_source_documents=True
        )
    
    async def _load_knowledge_base(self):
        """Load plant knowledge and research papers into vector stores"""
        try:
            # Load plant database
            await self._load_plant_data()
            
            # Load research papers
            await self._load_research_papers()
            
            self.logger.info("Knowledge base loaded successfully")
            
        except Exception as e:
            self.logger.error(f"Error loading knowledge base: {e}")
    
    async def _load_plant_data(self):
        """Load plant data into vector store"""
        plant_data_path = self.config.get('plant_database_path')
        if plant_data_path and os.path.exists(plant_data_path):
            with open(plant_data_path, 'r', encoding='utf-8') as f:
                plants = json.load(f)
            
            documents = []
            for plant in plants:
                content = self._format_plant_document(plant)
                doc = Document(
                    page_content=content,
                    metadata={
                        'plant_id': plant.get('id', ''),
                        'scientific_name': plant.get('scientific_name', ''),
                        'ayush_system': plant.get('ayush_system', ''),
                        'type': 'plant_profile'
                    }
                )
                documents.append(doc)
            
            if documents:
                await self._add_documents_to_vectorstore('plants', documents)
    
    async def _load_research_papers(self):
        """Load research papers into vector store"""
        papers_dir = self.config.get('research_papers_dir')
        if papers_dir and os.path.exists(papers_dir):
            documents = []
            
            for filename in os.listdir(papers_dir):
                if filename.endswith('.pdf'):
                    try:
                        loader = PyPDFLoader(os.path.join(papers_dir, filename))
                        docs = loader.load()
                        
                        # Split documents into chunks
                        text_splitter = RecursiveCharacterTextSplitter(
                            chunk_size=1000,
                            chunk_overlap=200,
                            separators=["\n\n", "\n", " ", ""]
                        )
                        chunks = text_splitter.split_documents(docs)
                        
                        for chunk in chunks:
                            chunk.metadata['source'] = filename
                            chunk.metadata['type'] = 'research_paper'
                        
                        documents.extend(chunks)
                        
                    except Exception as e:
                        self.logger.error(f"Error loading paper {filename}: {e}")
            
            if documents:
                await self._add_documents_to_vectorstore('papers', documents)
    
    def _format_plant_document(self, plant: Dict[str, Any]) -> str:
        """Format plant data for vector storage"""
        sections = []
        
        # Basic information
        sections.append(f"Scientific Name: {plant.get('scientific_name', 'Unknown')}")
        sections.append(f"Common Names: {', '.join(plant.get('common_names', []))}")
        sections.append(f"Family: {plant.get('family', 'Unknown')}")
        sections.append(f"AYUSH System: {plant.get('ayush_system', 'Unknown')}")
        
        # Medicinal properties
        if plant.get('medicinal_properties'):
            sections.append(f"Medicinal Properties: {', '.join(plant['medicinal_properties'])}")
        
        # Active compounds
        if plant.get('active_compounds'):
            sections.append(f"Active Compounds: {', '.join(plant['active_compounds'])}")
        
        # Diseases treated
        if plant.get('diseases_treated'):
            sections.append(f"Diseases Treated: {', '.join(plant['diseases_treated'])}")
        
        # Traditional uses
        if plant.get('traditional_uses'):
            sections.append(f"Traditional Uses: {plant['traditional_uses']}")
        
        # Modern research
        if plant.get('research_findings'):
            sections.append(f"Research Findings: {plant['research_findings']}")
        
        # Safety information
        if plant.get('contraindications'):
            sections.append(f"Contraindications: {', '.join(plant['contraindications'])}")
        
        return "\n".join(sections)
    
    async def _add_documents_to_vectorstore(self, store_name: str, documents: List[Document]):
        """Add documents to specified vector store"""
        try:
            vectorstore = self.vectorstores[store_name]
            vectorstore.add_documents(documents)
            self.logger.info(f"Added {len(documents)} documents to {store_name} vectorstore")
        except Exception as e:
            self.logger.error(f"Error adding documents to {store_name}: {e}")
    
    # Public API methods
    async def identify_plant(self, plant_description: str, image_analysis: Dict = None) -> Dict[str, Any]:
        """Use AI agent to identify and analyze a plant"""
        try:
            # Prepare context
            context = f"Plant description: {plant_description}"
            if image_analysis:
                context += f"\nImage analysis results: {json.dumps(image_analysis, indent=2)}"
            
            # Use plant expert agent
            result = await self.agents['plant_expert'].arun(
                f"Identify and analyze this plant: {context}"
            )
            
            return {
                'analysis': result,
                'confidence': 0.8,  # This would be calculated based on multiple factors
                'sources': [],  # Extract sources from agent's tool usage
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error in plant identification: {e}")
            return {'error': str(e)}
    
    async def chat_about_plants(self, question: str, session_id: str = None) -> Dict[str, Any]:
        """Have a conversation about plants using RAG"""
        try:
            result = self.chains['conversational_qa']({
                'question': question,
                'chat_history': self.memory['conversation'].buffer
            })
            
            return {
                'answer': result['answer'],
                'source_documents': [
                    {
                        'content': doc.page_content[:200],
                        'metadata': doc.metadata
                    } for doc in result.get('source_documents', [])
                ],
                'session_id': session_id
            }
            
        except Exception as e:
            self.logger.error(f"Error in chat: {e}")
            return {'error': str(e)}
    
    async def search_knowledge(self, query: str, search_type: str = 'plants') -> List[Dict[str, Any]]:
        """Search the knowledge base"""
        try:
            vectorstore = self.vectorstores.get(search_type, self.vectorstores['plants'])
            docs = vectorstore.similarity_search(query, k=10)
            
            return [
                {
                    'content': doc.page_content,
                    'metadata': doc.metadata,
                    'relevance_score': 0.0  # This would be the actual similarity score
                } for doc in docs
            ]
            
        except Exception as e:
            self.logger.error(f"Error in knowledge search: {e}")
            return []
    
    async def analyze_research_paper(self, paper_text: str) -> Dict[str, Any]:
        """Analyze and summarize a research paper"""
        try:
            summary = await self.chains['research_summary'].arun(research_text=paper_text)
            
            return {
                'summary': summary,
                'key_compounds': [],  # Extract using NER
                'plants_mentioned': [],  # Extract using NER
                'analysis_date': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing research paper: {e}")
            return {'error': str(e)}
    
    async def get_compound_information(self, compound_name: str) -> Dict[str, Any]:
        """Get detailed information about a chemical compound"""
        try:
            tool = ChemicalCompoundTool()
            result = await tool._arun(compound_name)
            
            return {
                'compound_analysis': result,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting compound information: {e}")
            return {'error': str(e)}