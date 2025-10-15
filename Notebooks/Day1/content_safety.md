# Challenge - Responsible AI: Exploring Content Filters in Azure AI Foundry

## Introduction

In this challenge, you will learn how to enhance the safety and reliability of your AI-powered applications by leveraging content filters and protection mechanisms available in Azure AI Foundry. Azure AI provides powerful tools to help developers create ethical AI solutions by filtering out harmful or inappropriate content from model outputs. You will explore how to work with these filters in the Azure AI Foundry Studio, adjust settings, and even create custom filters to block specific words or phrases.

Content filters are essential in ensuring that your AI models meet your organization's ethical guidelines and regulatory requirements. By the end of this challenge, you will be able to configure filters that align with your application's needs and ensure safer interactions.

## Pre-requisites

1. [Access to Azure AI Foundry](https://ai.azure.com) (See step 1 below).
2. An Azure AI Foundry resource created in an earlier challenge.

> NOTE: Make sure you have access to the Azure AI Foundry and an existing Azure AI Foundry resource, as these are required to complete this challenge.

## Challenges

This challenge will guide you through configuring and testing content filters using Azure AI Foundry.

### Navigate to Azure AI Foundry

- **Azure Portal**
  - Navigate to your already-created AI Foundry resource in the Azure Portal.
  
- **Direct link:** https://ai.azure.com/


### Adjust Filter Settings

1. Navigate to the "**Guardrails + Controls**" tab at the lower left.
2. Select "Content Filters"
   <img width="877" height="677" alt="image" src="https://github.com/user-attachments/assets/0458ea70-befa-41e7-9ad9-bb22b7f031ef" />

3. Click "**Create content filter**", then enter a name for your new filter.

    <img src="images/ch06img1.png" alt="aoai-filter-name" width="60%"/>

4. Experiment with the threshold sliders for filtering out offensive language or specific categories of content.

    <img src="images/ch06img2.png" alt="aoai-filter-sliders" width="60%"/>

    - The first screen of sliders controls the "**input filter**", meaning the content a user enters into the prompt.
    - The subsequent screen of sliders controls the "**output filter**", which is applied to content returned from the LLM.
5. On the final page, you will be presented with a list of existing model deployments that your content policy can be applied to. Select the row that matches the model in your program's app configuration, then click next. If prompted, click "Replace" to replace the existing default content filtering policy.

    <img src="images/ch06img3.png" alt="aoai-filter-deployment-list" width="60%"/>

6. **Test the changes** by running prompts through the model and observing the impact of the filters.



## Success Criteria

1. You have successfully navigated the Azure AI Foundry and adjusted the default content filter settings.
2. You experimented and observed the results of different filter settings.
3. You created and tested a custom blocklist to filter specific terms, phrases, or patterns.

## Learning Resources

- [How to configure content filters with Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/content-filters) - Detailed steps for configuring filtering in AOAI
- [Use a blocklist in Azure AI Foundry](https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/use-blocklists) - Help with explicitly filterering additional predefined terms, are specific to one's use case
- [Data, privacy, and security for Azure AI Foundry Service#Preventing abuse & harmful content generation](https://learn.microsoft.com/en-us/legal/cognitive-services/openai/data-privacy?tabs=azure-portal#preventing-abuse-and-harmful-content-generation) - General outline of content safety & abuse monitoring functionality 
