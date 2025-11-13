package com.example.s3_relay;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;

import java.time.Instant;

@Service
public class S3Service {
    
    private final S3Client s3Client;
    private final String bucketName;

    public S3Service(@Value("${aws.s3.bucket-name}") String bucketName,
                        @Value("${aws.s3.region}") String region) {

        this.bucketName = bucketName;

        this.s3Client = S3Client.builder()
                    .region(Region.of(region))
                    .build();
                        }

    public void uploadJson(String jsonPayload) {
        try {

            String fileName = "submission-" + Instant.now().toEpochMilli() + ".json";

            PutObjectRequest putObjectRequest = PutObjectRequest.builder()
                    .bucket(bucketName)
                    .key(fileName)
                    .contentType("application/json")
                    .build();

            s3Client.putObject(putObjectRequest, RequestBody.fromString(jsonPayload));

            System.out.println("--- UPLOAD S3 BEM-SUCEDIDO ---");
            System.out.println("Arquivo: " + fileName);
            System.out.println("------------------------------");
        } catch (Exception e) {
            System.err.println("Erro no upload para o S3: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
