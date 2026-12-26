package com.acme;

import software.amazon.awssdk.services.s3.S3Client;

public class Exporter {
    private final S3Client s3 = S3Client.create();

    // n9: no link, only a test ever calls the setter with a text.
    void export(ExportRequest request) {
        s3.putObject(r -> r.bucket(request.getBucketName()).key("k"), null);
    }
}
