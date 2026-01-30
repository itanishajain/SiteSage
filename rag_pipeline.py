from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import RetrievalQA
from typing import List, Dict

class RAGPipeline:
    def __init__(self, config):
        self.config = config
        self.llm = ChatOpenAI(
            model=self.config.LLM_MODEL,
            temperature=0.1,
            api_key=self.config.OPENAI_API_KEY
        )
        self.conversation_history = []
    
    def setup_qa_chain(self, vectorstore):
        """Setup RAG QA chain"""
        prompt = ChatPromptTemplate.from_template(self.config.SYSTEM_PROMPT)
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=self.llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": 4}),
            return_source_documents=True,
            chain_type_kwargs={"prompt": prompt}
        )
        return qa_chain
    
    def query(self, qa_chain, question: str) -> str:
        """Process query with conversation memory"""
        self.conversation_history.append({"role": "user", "content": question})
        
        # Limit history to last 5 exchanges
        recent_history = self.conversation_history[-10:]
        
        result = qa_chain.invoke({
            "query": question,
            "chat_history": recent_history
        })
        
        answer = result['result'].strip()
        
        # Enforce strict response rule
        if "not available" in answer.lower() or len(answer) < 10:
            answer = "The answer is not available on the provided website."
        
        self.conversation_history.append({"role": "assistant", "content": answer})
        
        return {
            "answer": answer,
            "sources": self._extract_sources(result.get('source_documents', []))
        }
    
    def _extract_sources(self, docs) -> List[Dict]:
        """Extract source metadata"""
        sources = []
        for doc in docs:
            sources.append({
                "content_preview": doc.page_content[:200] + "...",
                "source_url": doc.metadata.get('source', 'N/A'),
                "title": doc.metadata.get('title', 'N/A')
            })
        return sources
    
    def clear_memory(self):
        """Clear conversation memory for new session"""
        self.conversation_history = []
