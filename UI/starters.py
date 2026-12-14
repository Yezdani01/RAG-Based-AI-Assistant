"""Handwritten course prompts. No inference, network, or corpus scan on refresh."""
from random import SystemRandom

GROUPS = {
    'psychology': """How does self-attention work?
Why do transformers need positional information?
What does a word embedding represent?
Why split words into smaller tokens?
How do queries, keys and values work together?
Why does a decoder mask future tokens?
What does multi-head attention help a model learn?
How does a language model predict the next token?
What does a mixture of experts do?
Why does training a large model need so much memory?
What does a model learn during pretraining?
How do rewards guide a reasoning model?
What makes a document relevant to a RAG query?
Why split a long document into chunks?
How does a language model decide when to use a tool?
What can go wrong when an LLM grades another LLM?
Why can a model memorize training data and still fail?
What does the margin mean in an SVM?
How does a decision tree choose a split?
What does a neuron do with its inputs?
Why group unlabeled data into clusters?
How does a CNN detect patterns in an image?
What does pooling do to a feature map?
What is a policy in reinforcement learning?
How does an agent learn from delayed rewards?""",
    'compare_arrows': """How do precision and recall differ?
How do overfitting and underfitting differ?
When should I use classification instead of regression?
How do validation and test sets differ?
Compare supervised and unsupervised learning.
How do bias and variance affect prediction errors?
How does a false positive differ from a false negative?
When can accuracy be misleading compared with recall?
Compare a decision tree with an SVM.
How do Gini impurity and entropy measure a split?
Compare clustering with classification.
How does linear discriminant analysis differ from clustering?
How do hidden layers differ from output layers?
Compare max pooling with average pooling.
How does convolution differ from pooling?
Compare reinforcement learning with supervised learning.
How does a reward differ from a policy?
Compare exploration and exploitation in an RL agent.
How do encoder and decoder attention differ?
Compare self-attention with cross-attention.
How do tokens differ from embeddings?
Compare pretraining and fine-tuning.
How do PPO and GRPO differ?
Compare small and large chunks in retrieval.
Compare human evaluation with an LLM judge.""",
    'quiz': """Quiz me on confusion matrices, one question at a time.
Give me a short quiz on the bias–variance tradeoff.
Test whether I can spot overfitting from model scores.
Ask me to choose a metric for an imbalanced dataset.
Give me a practice problem on precision.
Test my understanding of recall with a numerical question.
Quiz me on training and validation splits.
Give me a task and let me identify the learning type.
Ask me to interpret a point on an ROC curve.
Test my understanding of decision tree nodes.
Give me a Gini impurity calculation to try.
Quiz me on support vectors and margins.
Ask me to identify a good clustering example.
Quiz me on neural network layers.
Give me a small max pooling exercise.
Test my understanding of convolution filters.
Ask me to identify the agent, state and action in a game.
Quiz me on rewards and policies.
Test my understanding of transformer attention.
Ask me why word order matters in a transformer.
Give me a practice question on tokenization.
Quiz me on the steps in a RAG pipeline.
Ask me to choose a chunk size for a retrieval task.
Test my understanding of tool use in language models.
Quiz me on evaluating generated answers.""",
    'lightbulb': """Explain gradient descent with a simple example.
Show me a confusion matrix for a spam filter.
Calculate recall for 8 true positives and 2 missed cases.
Explain why 99% accuracy can hide a bad classifier.
Show me how to split 1,000 samples for model evaluation.
Explain the curse of dimensionality with a picture in words.
Show how adding noise can lead to overfitting.
Walk me through a tiny decision tree for a yes-or-no choice.
Show how to compute Gini impurity for a balanced node.
Explain an SVM boundary using two groups of points.
Walk me through one step of k-means clustering.
Show how a neuron combines two weighted inputs.
Explain pooling using a two-by-two grid.
Show how a convolution filter can detect an edge.
Walk me through one reinforcement learning step in a maze.
Give an example of a reward that encourages the wrong action.
Use a sentence to show how attention links two words.
Show how a word can be split into several tokens.
Explain embeddings using two words with similar meanings.
Show why swapping two words changes a sentence’s meaning.
Walk me through the next-token prediction process.
Trace a study question through a RAG pipeline.
Show how a chunk boundary can split an answer.
Give an example of an LLM using a calculator tool.
Show me a simple rubric for judging two AI answers."""
}

POOLS = {icon: questions.splitlines() for icon, questions in GROUPS.items()}


def pick_starters(previous=()):
    rng = SystemRandom()
    excluded = {question for _, question in previous}
    choices = [(icon, rng.choice([q for q in pool if q not in excluded]))
               for icon, pool in POOLS.items()]
    rng.shuffle(choices)
    return choices
