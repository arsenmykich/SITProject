using System;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Threading.Tasks;
using Azure;
using Azure.AI.TextAnalytics;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Http;
using Microsoft.Extensions.Logging;

namespace ChatApp.Infrastructure.Services
{
    public interface ISentimentAnalysisService
    {
        Task<(double score, string label)> AnalyzeSentimentAsync(string text);
    }

    public class SentimentAnalysisService : ISentimentAnalysisService
    {
        private readonly TextAnalyticsClient? _textAnalyticsClient;
        private readonly ILogger<SentimentAnalysisService> _logger;
        private readonly bool _useAzureService;
        private readonly bool _useMlService;
        private readonly string? _mlServiceUrl;
        private readonly HttpClient _httpClient;

        public SentimentAnalysisService(IConfiguration configuration, ILogger<SentimentAnalysisService> logger, IHttpClientFactory? httpClientFactory = null)
        {
            _logger = logger;
            
            // Initialize HTTP client for ML service
            _httpClient = httpClientFactory?.CreateClient() ?? new HttpClient();
            _httpClient.Timeout = TimeSpan.FromSeconds(30);
            
            // Check ML Service configuration (priority)
            _mlServiceUrl = configuration["MLService:Url"];
            _useMlService = !string.IsNullOrEmpty(_mlServiceUrl);
            
            if (_useMlService)
            {
                _logger.LogInformation("ML Service configured: {Url}", _mlServiceUrl);
            }
            
            // Check Azure configuration (fallback)
            var endpoint = configuration["AzureCognitiveServices:Endpoint"] ?? configuration["TextAnalytics:Endpoint"];
            var subscriptionKey = configuration["AzureCognitiveServices:SubscriptionKey"] ?? configuration["TextAnalytics:ApiKey"];
            
            // Check if Azure credentials are configured
            if (!string.IsNullOrEmpty(endpoint) && 
                !string.IsNullOrEmpty(subscriptionKey) && 
                !subscriptionKey.Contains("ВСТАВТЕ_ВАШ_КЛЮЧ_СЮДИ") &&
                !subscriptionKey.Contains("your-subscription-key"))
            {
                try
                {
                    var credential = new AzureKeyCredential(subscriptionKey);
                    _textAnalyticsClient = new TextAnalyticsClient(new Uri(endpoint), credential);
                    _useAzureService = true;
                    _logger.LogInformation("Azure Text Analytics client initialized successfully (fallback)");
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Failed to initialize Azure Text Analytics client");
                    _useAzureService = false;
                }
            }
            else
            {
                _useAzureService = false;
            }
            
            if (!_useMlService && !_useAzureService)
            {
                _logger.LogWarning("Neither ML Service nor Azure Cognitive Services configured, using mock sentiment analysis");
            }
        }

        public async Task<(double score, string label)> AnalyzeSentimentAsync(string text)
        {
            if (string.IsNullOrWhiteSpace(text))
            {
                return (0.5, "Neutral");
            }

            // Priority 1: Use ML Service (Python RoBERTa model)
            if (_useMlService && !string.IsNullOrEmpty(_mlServiceUrl))
            {
                try
                {
                    _logger.LogInformation("🔍 Attempting to use ML Service at {Url}", _mlServiceUrl);
                    var result = await AnalyzeWithMlServiceAsync(text);
                    _logger.LogInformation("✅ ML Service returned: {Label} (score: {Score})", result.label, result.score);
                    return result;
                }
                catch (HttpRequestException ex)
                {
                    _logger.LogError(ex, "❌ HTTP error calling ML Service at {Url}. Status: {StatusCode}. Make sure the Python ML service is running.", _mlServiceUrl, ex.Message);
                    _logger.LogWarning("💡 To start the ML service, run: python ml_api.py");
                }
                catch (TaskCanceledException ex)
                {
                    _logger.LogError(ex, "❌ Timeout calling ML Service at {Url}. The service may be slow or unresponsive.", _mlServiceUrl);
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "❌ Error calling ML Service at {Url}: {Error}. Falling back to next option", _mlServiceUrl, ex.Message);
                    _logger.LogError("Stack trace: {StackTrace}", ex.StackTrace);
                }
            }
            else
            {
                _logger.LogWarning("⚠️ ML Service not configured. _useMlService={UseMl}, _mlServiceUrl={Url}", _useMlService, _mlServiceUrl ?? "null");
            }

            // Priority 2: Use Azure (if configured)
            if (_useAzureService && _textAnalyticsClient != null)
            {
                try
                {
                    return await AnalyzeWithAzureAsync(text);
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Error calling Azure Text Analytics, falling back to mock service");
                }
            }

            // Priority 3: Use mock service
            return await AnalyzeWithMockAsync(text);
        }

        private async Task<(double score, string label)> AnalyzeWithMlServiceAsync(string text)
        {
            try
            {
                _logger.LogInformation("Analyzing sentiment with ML Service (RoBERTa): {Text}", text);
                
                var requestBody = new
                {
                    text = text
                };
                
                var json = JsonSerializer.Serialize(requestBody);
                var content = new StringContent(json, Encoding.UTF8, "application/json");
                
                var response = await _httpClient.PostAsync($"{_mlServiceUrl}/predict", content);
                response.EnsureSuccessStatusCode();
                
                var responseContent = await response.Content.ReadAsStringAsync();
                _logger.LogDebug("ML Service raw response: {Response}", responseContent);
                
                var result = JsonSerializer.Deserialize<MlServiceResponse>(responseContent, new JsonSerializerOptions
                {
                    PropertyNameCaseInsensitive = true
                });
                
                if (result == null)
                {
                    _logger.LogError("Failed to deserialize ML Service response: {Response}", responseContent);
                    throw new Exception("Invalid response from ML Service");
                }
                
                _logger.LogDebug("Deserialized - IsToxic: {IsToxic}, SentimentLabel: {SentimentLabel}, ToxicProb: {ToxicProb}, Score: {Score}", 
                    result.IsToxic, result.SentimentLabel, result.ToxicProbability, result.Score);
                
                // Convert ML Service response to our format
                // ML Service returns: Toxic -> Negative, Normal -> Neutral
                // Score is the toxic probability (0-1)
                var score = result.Score;
                var label = result.SentimentLabel ?? (result.IsToxic ? "Negative" : "Neutral");
                
                _logger.LogInformation("ML Service sentiment analysis result: {Label} (score: {Score}, toxic_prob: {ToxicProb}, is_toxic: {IsToxic})", 
                    label, score, result.ToxicProbability, result.IsToxic);
                
                return (Math.Max(0, Math.Min(1, score)), label);
            }
            catch (HttpRequestException ex)
            {
                _logger.LogError(ex, "HTTP error calling ML Service at {Url}", _mlServiceUrl);
                throw;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error calling ML Service");
                throw;
            }
        }

        private async Task<(double score, string label)> AnalyzeWithAzureAsync(string text)
        {
            try
            {
                _logger.LogInformation("Analyzing sentiment with Azure Text Analytics: {Text}", text);
                
                var response = await _textAnalyticsClient!.AnalyzeSentimentAsync(text);
                var documentSentiment = response.Value;
                
                double score;
                string label = documentSentiment.Sentiment.ToString();
                
                // Convert Azure confidence scores to our 0-1 scale
                switch (documentSentiment.Sentiment)
                {
                    case TextSentiment.Positive:
                        score = 0.5 + (documentSentiment.ConfidenceScores.Positive / 2.0);
                        break;
                    case TextSentiment.Negative:
                        score = 0.5 - (documentSentiment.ConfidenceScores.Negative / 2.0);
                        break;
                    case TextSentiment.Neutral:
                    case TextSentiment.Mixed:
                    default:
                        score = 0.5;
                        label = "Neutral";
                        break;
                }

                _logger.LogInformation("Azure sentiment analysis result: {Label} (score: {Score})", label, score);
                return (Math.Max(0, Math.Min(1, score)), label);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error calling Azure Text Analytics, falling back to mock service");
                throw;
            }
        }

        private async Task<(double score, string label)> AnalyzeWithMockAsync(string text)
        {
            _logger.LogInformation("Using mock sentiment analysis for: {Text}", text);
            
            // Simple keyword-based sentiment analysis for demo/fallback
            text = text.ToLower();
            
            var positiveWords = new[] { "good", "great", "excellent", "awesome", "love", "happy", "wonderful", "amazing", "fantastic", "nice", "cool", "super" };
            var negativeWords = new[] { "bad", "terrible", "awful", "hate", "sad", "angry", "horrible", "disgusting", "worst", "sucks", "stupid" };
            
            int positiveCount = 0;
            int negativeCount = 0;
            
            foreach (var word in positiveWords)
            {
                if (text.Contains(word))
                    positiveCount++;
            }
            
            foreach (var word in negativeWords)
            {
                if (text.Contains(word))
                    negativeCount++;
            }
            
            // Calculate sentiment score
            double score;
            string label;
            
            if (positiveCount > negativeCount)
            {
                score = 0.7 + (Math.Min(positiveCount - negativeCount, 3) * 0.1);
                label = "Positive";
            }
            else if (negativeCount > positiveCount)
            {
                score = 0.3 - (Math.Min(negativeCount - positiveCount, 3) * 0.1);
                label = "Negative";
            }
            else
            {
                score = 0.5;
                label = "Neutral";
            }
            
            // Simulate async operation
            await Task.Delay(50);
            
            _logger.LogInformation("Mock sentiment analysis result: {Label} (score: {Score})", label, score);
            return (Math.Max(0, Math.Min(1, score)), label);
        }
    }

    // Response model for ML Service
    internal class MlServiceResponse
    {
        [JsonPropertyName("text")]
        public string Text { get; set; } = string.Empty;
        
        [JsonPropertyName("toxic_probability")]
        public double ToxicProbability { get; set; }
        
        [JsonPropertyName("normal_probability")]
        public double NormalProbability { get; set; }
        
        [JsonPropertyName("is_toxic")]
        public bool IsToxic { get; set; }
        
        [JsonPropertyName("label")]
        public string Label { get; set; } = string.Empty;
        
        [JsonPropertyName("sentiment_label")]
        public string? SentimentLabel { get; set; }
        
        [JsonPropertyName("score")]
        public double Score { get; set; }
        
        [JsonPropertyName("threshold")]
        public double Threshold { get; set; }
    }
} 