package com.example.s3_relay;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;

import java.util.Map;
import com.fasterxml.jackson.databind.ObjectMapper;

@Controller
public class WebController {

    private final S3Service s3Service;
    private final ObjectMapper objectMapper = new ObjectMapper();

    public WebController(S3Service s3Service) {
        this.s3Service = s3Service;
    }

    @GetMapping("/")
    public String showForm() {
        return "index";
    }

    @PostMapping("/submit")
    public String handleFormSubmit(
        @RequestParam String name,
        @RequestParam String email,
        @RequestParam String message
    ) {
        Map<String, String> submissionData = Map.of(
            "submitterName", name,
            "submitterEmail", email,
            "messageContent", message
        );

        try {
            String jsonPayload = objectMapper.writeValueAsString(submissionData);

            s3Service.uploadJson(jsonPayload);
        } catch (Exception e) {
            System.err.println("Erro ao converter dados para JSON: " + e.getMessage());
        }

        return "redirect:/";
    }
}