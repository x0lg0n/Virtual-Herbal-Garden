export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-green-50 to-green-100">
      <main className="container mx-auto px-4 py-8">
        <div className="text-center">
          <h1 className="text-4xl font-bold text-green-800 mb-4">
            🌿 Virtual Herbal Garden
          </h1>
          <p className="text-xl text-green-600 mb-8">
            AI-Powered Plant Identification & Research Platform
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mt-12">
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="text-3xl mb-4">🤖</div>
              <h3 className="text-lg font-semibold mb-2">AI Plant Detection</h3>
              <p className="text-gray-600">Advanced computer vision for plant identification</p>
            </div>
            
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="text-3xl mb-4">🌐</div>
              <h3 className="text-lg font-semibold mb-2">3D Visualization</h3>
              <p className="text-gray-600">Immersive virtual garden experiences</p>
            </div>
            
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="text-3xl mb-4">🧠</div>
              <h3 className="text-lg font-semibold mb-2">AI Knowledge</h3>
              <p className="text-gray-600">LangChain-powered botanical insights</p>
            </div>
            
            <div className="bg-white p-6 rounded-lg shadow-lg">
              <div className="text-3xl mb-4">📚</div>
              <h3 className="text-lg font-semibold mb-2">Research Database</h3>
              <p className="text-gray-600">Comprehensive AYUSH knowledge base</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}